import os
import re
import sqlite3
import pytest

os.environ.setdefault("FLASK_SECRET_KEY", "local-test-only")
os.environ.setdefault("SMS_API_KEY", "dummy-test-key")
os.environ.setdefault("ADMIN_PASSWORD", "local-test-password")

import app as secure

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(secure, "DB", str(tmp_path / "test.db"))
    secure.requests_log.clear()
    secure.init_db()
    return secure.app.test_client()

def token(client, path):
    return re.search(r'name="csrf_token"\s+value="([^"]+)"',
                     client.get(path).get_data(as_text=True)).group(1)

def submit(client):
    response = client.post("/enquire", data={
        "name": "Test Student", "phone": "0000000000",
        "course": "Python", "consent": "yes",
        "csrf_token": token(client, "/")
    }, follow_redirects=True)
    return re.search(r'id="withdrawal-code">([^<]+)',
                     response.get_data(as_text=True)).group(1)

def count():
    with sqlite3.connect(secure.DB) as conn:
        return conn.execute("SELECT COUNT(*) FROM enquiries").fetchone()[0]

def test_withdrawal_route(client):
    assert client.get("/withdraw").status_code == 200

def test_valid_code_deletes_only_own_record(client):
    code = submit(client)
    submit(client)
    assert client.post("/withdraw", data={
        "code": code, "csrf_token": token(client, "/withdraw")
    }).status_code == 200
    assert count() == 1
    assert client.post("/withdraw", data={
        "code": code, "csrf_token": token(client, "/withdraw")
    }).status_code == 400

def test_invalid_code_preserves_record(client):
    submit(client)
    assert client.post("/withdraw", data={
        "code": "A"*43, "csrf_token": token(client, "/withdraw")
    }).status_code == 400
    assert count() == 1

def test_withdrawal_requires_csrf(client):
    code = submit(client)
    assert client.post("/withdraw", data={"code": code}).status_code == 403
    assert count() == 1

def test_code_not_stored_plaintext(client):
    code = submit(client)
    with sqlite3.connect(secure.DB) as conn:
        digest = conn.execute("SELECT withdrawal_hash FROM enquiries").fetchone()[0]
    assert digest != code
    assert len(digest) == 64
