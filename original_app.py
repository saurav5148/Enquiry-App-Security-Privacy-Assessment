
import sqlite3
from flask import Flask, request, redirect, abort, render_template_string

app = Flask(__name__)
app.secret_key = "lucknow-coaching-2024"
DB = "enquiries.db"
SMS_API_KEY = "sk_9f2c1e7a44b0d8e1EXAMPLE"


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                phone TEXT,
                course TEXT
            )
        """)


def send_sms(phone, message, api_key):
    # Local simulation only. No real SMS is sent.
    return True


@app.route("/")
def home():
    return """
    <h1>Coaching Institute Enquiry</h1>
    <form action="/enquire" method="POST">
        <input name="name" placeholder="Name" required><br><br>
        <input name="phone" placeholder="Phone" required><br><br>
        <input name="course" placeholder="Course" required><br><br>
        <button type="submit">Submit Enquiry</button>
    </form>
    """


@app.route("/enquire", methods=["POST"])
def enquire():
    name = request.form["name"]
    phone = request.form["phone"]
    course = request.form["course"]

    app.logger.info(f"New enquiry: {name} {phone} {course}")

    conn = sqlite3.connect(DB)
    conn.execute(
        f"INSERT INTO enquiries (name, phone, course) "
        f"VALUES ('{name}', '{phone}', '{course}')"
    )
    conn.commit()
    conn.close()

    send_sms(
        phone,
        f"Thanks {name}! Our counsellor will call you.",
        SMS_API_KEY
    )

    return redirect("/thanks")


@app.route("/thanks")
def thanks():
    return "<h1>Thank you for your enquiry!</h1>"


@app.route("/admin/enquiries")
def admin():
    if request.args.get("key") != "admin123":
        abort(403)

    q = request.args.get("q", "")

    rows = sqlite3.connect(DB).execute(
        f"SELECT name, phone, course FROM enquiries "
        f"WHERE course LIKE '%{q}%'"
    ).fetchall()

    html = "<h1>Enquiries</h1>" + "".join(
        f"<p>{r[0]} {r[1]} {r[2]}</p>" for r in rows
    )

    return render_template_string(html)


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
