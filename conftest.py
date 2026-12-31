import pytest
from cryptography.fernet import Fernet

@pytest.fixture(autouse=True)
def isolated_encryption_key(monkeypatch):
    monkeypatch.setenv("ENQUIRY_ENCRYPTION_KEY", Fernet.generate_key().decode())
