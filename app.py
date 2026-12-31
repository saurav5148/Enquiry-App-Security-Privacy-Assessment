
import os
from cryptography.fernet import Fernet
import hmac
import hashlib
import sqlite3
import secrets
import time
import re
from collections import defaultdict, deque
from contextlib import closing
from datetime import datetime, timedelta, timezone
from functools import wraps
from threading import Lock

from flask import (
    Flask, request, redirect, abort,
    render_template_string, session
)

app = Flask(__name__)

app.secret_key = os.environ["FLASK_SECRET_KEY"]
SMS_API_KEY = os.environ["SMS_API_KEY"]
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]

DB = os.getenv("ENQUIRY_DB", "encrypted_enquiries.db")
RETENTION_DAYS = 90
RATE_LIMIT = 5
RATE_WINDOW = 60

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Strict",
    MAX_CONTENT_LENGTH=8192
)

requests_log = defaultdict(deque)
rate_lock = Lock()


def cipher():
    return Fernet(os.environ["ENQUIRY_ENCRYPTION_KEY"].encode())


def encrypt_field(value):
    return cipher().encrypt(value.encode()).decode()


def decrypt_field(value):
    return cipher().decrypt(value.encode()).decode()


def init_db():
    cipher()  # Fail closed if the key is missing or invalid.
    with closing(sqlite3.connect(DB)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                course TEXT NOT NULL,
                consent INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        columns = {row[1] for row in conn.execute("PRAGMA table_info(enquiries)")}
        if "withdrawal_hash" not in columns:
            conn.execute("ALTER TABLE enquiries ADD COLUMN withdrawal_hash TEXT")
        conn.commit()


def send_sms(phone, message, api_key):
    # Local simulation only.
    # No external SMS requests are made.
    return True


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


def check_csrf():
    expected = session.get("csrf_token", "")
    supplied = request.form.get("csrf_token", "")

    if not expected or not hmac.compare_digest(expected, supplied):
        abort(403)


def rate_allowed(scope, limit):
    key = (scope, request.remote_addr)
    now = time.monotonic()

    with rate_lock:
        for old_key in list(requests_log):
            queue = requests_log[old_key]
            while queue and now - queue[0] >= RATE_WINDOW:
                queue.popleft()
            if not queue:
                del requests_log[old_key]

        queue = requests_log[key]

        if len(queue) >= limit:
            return False

        queue.append(now)
        return True


def purge_expired():
    cutoff = (
        datetime.now(timezone.utc)
        - timedelta(days=RETENTION_DAYS)
    ).isoformat()

    with closing(sqlite3.connect(DB)) as conn:
        conn.execute(
            "DELETE FROM enquiries WHERE created_at <= ?",
            (cutoff,)
        )
        conn.commit()


def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            abort(403)
        return func(*args, **kwargs)

    return wrapper


@app.before_request
def retention_check():
    purge_expired()


@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    return response


@app.route("/")
def home():
    return render_template_string("""
        <h1>Coaching Institute Enquiry</h1>

        <p>Privacy Notice: Your name, phone number and
        course preference are collected to respond to
        your admission enquiry.</p>

        <p>Records are retained for up to 90 days under
        the demonstration retention policy.</p>

        <p>To withdraw consent or request deletion,
        use your private withdrawal code or contact the institute administrator.</p>

        <form action="/enquire" method="POST">
            <input type="hidden" name="csrf_token"
                   value="{{ token }}">

            <input name="name" placeholder="Name"
                   maxlength="100" required><br><br>

            <input name="phone" placeholder="Phone"
                   maxlength="10" required><br><br>

            <input name="course" placeholder="Course"
                   maxlength="100" required><br><br>

            <label>
                <input type="checkbox" name="consent"
                       value="yes" required>
                I consent to the stated use of my data.
            </label>

            <br><br>
            <button type="submit">Submit Enquiry</button>
        </form>

        <p><a href="/withdraw">Withdraw Consent</a></p>
        <p><a href="/admin/login">Admin Login</a></p>
    """, token=csrf_token())


@app.route("/enquire", methods=["POST"])
def enquire():
    check_csrf()

    if not rate_allowed("enquiry", RATE_LIMIT):
        return "Too many requests. Try again later.", 429

    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    course = request.form.get("course", "").strip()
    consent = request.form.get("consent")

    if consent != "yes":
        return "Consent is required.", 400

    if not name or len(name) > 100:
        return "Invalid name.", 400

    if not re.fullmatch(r"[0-9]{10}", phone):
        return "Invalid phone number.", 400

    if not course or len(course) > 100:
        return "Invalid course.", 400

    created_at = datetime.now(timezone.utc).isoformat()
    withdrawal_code = secrets.token_urlsafe(32)
    withdrawal_hash = hashlib.sha256(withdrawal_code.encode()).hexdigest()

    with closing(sqlite3.connect(DB)) as conn:
        conn.execute("""
            INSERT INTO enquiries
            (name, phone, course, consent, created_at, withdrawal_hash)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (encrypt_field(name), encrypt_field(phone), encrypt_field(course), 1, created_at, withdrawal_hash))

        conn.commit()

    app.logger.info("New enquiry recorded")

    send_sms(
        phone,
        "Thank you for your enquiry.",
        SMS_API_KEY
    )

    session["withdrawal_code"] = withdrawal_code
    return redirect("/thanks")


@app.route("/thanks")
def thanks():
    code = session.pop("withdrawal_code", None)
    return render_template_string("""
        <h1>Thank you for your enquiry!</h1>
        {% if code %}
        <p>Save this private withdrawal code. It is shown only once.</p>
        <code id="withdrawal-code">{{ code }}</code>
        {% endif %}
        <p><a href="/withdraw">Withdraw Consent</a></p>
    """, code=code)


@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if request.method == "POST":
        check_csrf()
        if not rate_allowed("withdraw", 5):
            return "Too many requests.", 429
        code = request.form.get("code", "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]{43}", code):
            return "Invalid or expired withdrawal code.", 400
        digest = hashlib.sha256(code.encode()).hexdigest()
        with closing(sqlite3.connect(DB)) as conn:
            result = conn.execute(
                "DELETE FROM enquiries WHERE withdrawal_hash = ?", (digest,)
            )
            conn.commit()
        if result.rowcount != 1:
            return "Invalid or expired withdrawal code.", 400
        return "Consent withdrawn. Enquiry deleted."
    return render_template_string("""
        <h1>Withdraw Consent</h1>
        <form method="POST">
            <input type="hidden" name="csrf_token" value="{{ token }}">
            <input type="password" name="code" required maxlength="43">
            <button type="submit">Withdraw and delete enquiry</button>
        </form>
    """, token=csrf_token())


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        check_csrf()

        if not rate_allowed("login", 5):
            return "Too many login attempts.", 429

        password = request.form.get("password", "")

        if hmac.compare_digest(
            password.encode(), ADMIN_PASSWORD.encode()
        ):
            session.clear()
            session["admin"] = True
            return redirect("/admin/enquiries")

        return "Invalid credentials.", 403

    return render_template_string("""
        <h1>Admin Login</h1>

        <form method="POST">
            <input type="hidden" name="csrf_token"
                   value="{{ token }}">

            <input type="password" name="password"
                   placeholder="Admin Password" required>

            <button type="submit">Login</button>
        </form>
    """, token=csrf_token())


@app.route("/admin/enquiries")
@admin_required
def admin():
    q = request.args.get("q", "")[:100]

    with closing(sqlite3.connect(DB)) as conn:
        rows = []
        for record_id, name, phone, course in conn.execute("""
            SELECT id, name, phone, course FROM enquiries ORDER BY id DESC
        """):
            plain_course = decrypt_field(course)
            if q.casefold() in plain_course.casefold():
                rows.append((record_id, decrypt_field(name),
                             decrypt_field(phone), plain_course))
                if len(rows) == 100:
                    break

    return render_template_string("""
        <h1>Enquiries</h1>

        <form method="GET">
            <input name="q" placeholder="Search course"
                   value="{{ q }}">
            <button type="submit">Search</button>
        </form>

        {% for row in rows %}
            <p>{{ row[1] }} |
               {{ row[2] }} |
               {{ row[3] }}</p>

            <form method="POST"
                  action="/admin/delete/{{ row[0] }}">
                <input type="hidden" name="csrf_token"
                       value="{{ token }}">
                <button type="submit">Delete Record</button>
            </form>
        {% endfor %}

        <form method="POST" action="/admin/logout">
            <input type="hidden" name="csrf_token"
                   value="{{ token }}">
            <button type="submit">Logout</button>
        </form>
    """, rows=rows, q=q, token=csrf_token())


@app.route("/admin/delete/<int:record_id>", methods=["POST"])
@admin_required
def delete_record(record_id):
    check_csrf()

    with closing(sqlite3.connect(DB)) as conn:
        conn.execute(
            "DELETE FROM enquiries WHERE id = ?",
            (record_id,)
        )
        conn.commit()

    return redirect("/admin/enquiries")


@app.route("/admin/logout", methods=["POST"])
@admin_required
def logout():
    check_csrf()
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
