import sqlite3
import pytest
from cryptography.fernet import Fernet, InvalidToken
from test_security import clients, submit, login, secure, original


def test_original_plaintext_fixed_ciphertext(clients):
    old, new = clients
    assert submit(old, False).status_code == 302
    assert submit(new).status_code == 302
    expected = ("Test Student", "0000000000", "Python")
    with sqlite3.connect(original.DB) as conn:
        assert conn.execute("SELECT name, phone, course FROM enquiries").fetchone() == expected
    with sqlite3.connect(secure.DB) as conn:
        row = conn.execute("SELECT name, phone, course FROM enquiries").fetchone()
    assert all(a != b for a, b in zip(row, expected))
    assert tuple(map(secure.decrypt_field, row)) == expected


def test_encrypted_search(clients):
    _, new = clients
    assert submit(new).status_code == 302
    assert submit(new, course="Java").status_code == 302
    assert login(new).status_code == 302
    page = new.get("/admin/enquiries?q=python").get_data(as_text=True)
    assert "Test Student" in page and "0000000000" in page
    assert "Java" not in page


def test_wrong_key_rejected(clients, monkeypatch):
    _, new = clients
    assert submit(new).status_code == 302
    with sqlite3.connect(secure.DB) as conn:
        value = conn.execute("SELECT phone FROM enquiries").fetchone()[0]
    monkeypatch.setenv("ENQUIRY_ENCRYPTION_KEY", Fernet.generate_key().decode())
    with pytest.raises(InvalidToken):
        secure.decrypt_field(value)


def test_missing_key_rejected(monkeypatch):
    monkeypatch.delenv("ENQUIRY_ENCRYPTION_KEY", raising=False)
    with pytest.raises(KeyError):
        secure.encrypt_field("Test Student")
