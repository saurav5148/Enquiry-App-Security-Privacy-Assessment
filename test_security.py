
import os
import re
import sqlite3
import logging
from datetime import datetime, timedelta, timezone

import pytest

os.environ["FLASK_SECRET_KEY"] = "automated-test-secret"
os.environ["SMS_API_KEY"] = "dummy-test-key"
os.environ["ADMIN_PASSWORD"] = "LocalTest@2027!"

import app as secure
import original_app as original


@pytest.fixture
def clients(tmp_path, monkeypatch):
    monkeypatch.setattr(
        secure, "DB", str(tmp_path / "secure.db")
    )
    monkeypatch.setattr(
        original, "DB", str(tmp_path / "original.db")
    )

    secure.requests_log.clear()
    secure.init_db()
    original.init_db()

    original.app.config.update(
        TESTING=True,
        PROPAGATE_EXCEPTIONS=False
    )
    secure.app.config.update(TESTING=True)

    return original.app.test_client(), secure.app.test_client()


def token(client, path="/"):
    response = client.get(path)
    return re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.get_data(as_text=True)
    ).group(1)


def submit(client, fixed=True, **changes):
    data = {
        "name": "Test Student",
        "phone": "0000000000",
        "course": "Python"
    }

    if fixed:
        data["csrf_token"] = token(client)
        data["consent"] = "yes"

    data.update(changes)
    return client.post("/enquire", data=data)


def login(client):
    return client.post(
        "/admin/login",
        data={
            "password": "LocalTest@2027!",
            "csrf_token": token(client, "/admin/login")
        }
    )


def test_normal_enquiry(clients):
    old, new = clients
    assert submit(old, False).status_code == 302
    assert submit(new).status_code == 302


def test_sql_apostrophe(clients):
    old, new = clients

    assert submit(
        old, False, name="Test O'Neil"
    ).status_code == 500

    assert submit(
        new, name="Test O'Neil"
    ).status_code == 302


def test_secrets_configuration():
    assert original.app.secret_key == "lucknow-coaching-2024"
    assert secure.app.secret_key == os.environ["FLASK_SECRET_KEY"]
    assert secure.SMS_API_KEY == os.environ["SMS_API_KEY"]


def test_html_escaping(clients):
    old, new = clients
    payload = "<h2>Security Test</h2>"

    assert submit(old, False, name=payload).status_code == 302
    assert submit(new, name=payload).status_code == 302

    old_page = old.get(
        "/admin/enquiries?key=admin123"
    ).get_data(as_text=True)

    assert payload in old_page

    assert login(new).status_code == 302

    new_page = new.get(
        "/admin/enquiries"
    ).get_data(as_text=True)

    assert payload not in new_page
    assert "&lt;h2&gt;" in new_page


def test_rate_limiting(clients):
    old, new = clients

    for _ in range(6):
        assert submit(old, False).status_code == 302

    for _ in range(5):
        assert submit(new).status_code == 302

    assert submit(new).status_code == 429


def test_old_admin_key_rejected(clients):
    old, new = clients
    path = "/admin/enquiries?key=admin123"

    assert old.get(path).status_code == 200
    assert new.get(path).status_code == 403


def test_admin_login(clients):
    _, new = clients

    assert new.get("/admin/enquiries").status_code == 403
    assert login(new).status_code == 302
    assert new.get("/admin/enquiries").status_code == 200


def test_consent_required(clients):
    old, new = clients

    assert submit(old, False).status_code == 302
    assert submit(new, consent="").status_code == 400


def test_privacy_notice(clients):
    old, new = clients

    assert b"Privacy Notice" not in old.get("/").data
    assert b"Privacy Notice" in new.get("/").data


def test_csrf_protection(clients):
    old, new = clients

    data = {
        "name": "Test Student",
        "phone": "0000000000",
        "course": "Python",
        "consent": "yes"
    }

    assert old.post(
        "/enquire", data=data
    ).status_code == 302

    assert new.post(
        "/enquire", data=data
    ).status_code == 403


def test_phone_validation(clients):
    old, new = clients

    assert submit(
        old, False, phone="invalid"
    ).status_code == 302

    assert submit(
        new, phone="invalid"
    ).status_code == 400


def test_personal_data_logging(clients, caplog):
    old, new = clients

    with caplog.at_level(logging.INFO):
        submit(old, False)

    assert "0000000000" in caplog.text

    caplog.clear()

    with caplog.at_level(logging.INFO):
        submit(new)

    assert "0000000000" not in caplog.text
    assert "Test Student" not in caplog.text


def test_data_retention(clients):
    old, new = clients

    submit(old, False)

    expired = (
        datetime.now(timezone.utc)
        - timedelta(days=91)
    ).isoformat()

    with sqlite3.connect(secure.DB) as conn:
        conn.execute(
            """INSERT INTO enquiries
            (name, phone, course, consent, created_at)
            VALUES (?, ?, ?, ?, ?)""",
            ("Expired Test", "0000000000",
             "Python", 1, expired)
        )

    new.get("/")

    with sqlite3.connect(secure.DB) as conn:
        assert conn.execute(
            "SELECT COUNT(*) FROM enquiries"
        ).fetchone()[0] == 0

    with sqlite3.connect(original.DB) as conn:
        assert conn.execute(
            "SELECT COUNT(*) FROM enquiries"
        ).fetchone()[0] == 1


def test_record_deletion(clients):
    _, new = clients

    assert submit(new).status_code == 302
    assert login(new).status_code == 302

    csrf = token(new, "/admin/enquiries")

    response = new.post(
        "/admin/delete/1",
        data={"csrf_token": csrf}
    )

    assert response.status_code == 302

    with sqlite3.connect(secure.DB) as conn:
        assert conn.execute(
            "SELECT COUNT(*) FROM enquiries"
        ).fetchone()[0] == 0


def test_admin_search_quotes(clients):
    old, new = clients

    assert old.get(
        "/admin/enquiries",
        query_string={"key": "admin123", "q": "'"}
    ).status_code == 500

    assert login(new).status_code == 302

    assert new.get(
        "/admin/enquiries",
        query_string={"q": "'"}
    ).status_code == 200
