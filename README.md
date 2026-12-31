# Enquiry App Security and Privacy Assessment

**Prepared by:** Saurav Pandey  
**Project:** Nirmaan AI – Sprint 3

## Project Overview

Security and privacy assessment of a Flask-based coaching institute enquiry application. The project verifies AI-generated security claims, implements security improvements and documents local regression testing.

## Security Improvements

- Secure SQL operations and HTML rendering.
- Fernet encryption of personal information.
- Environment-based credential configuration.
- Password-protected administrative access.
- Consent, withdrawal and deletion controls.
- Rate limiting and CSRF protection.

## Local Setup – PowerShell

```powershell
python -m pip install -r requirements.txt

$env:FLASK_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
$env:SMS_API_KEY = "dummy-local-key"
$env:ADMIN_PASSWORD = "LocalDemoOnly@2027!"
$env:ENQUIRY_ENCRYPTION_KEY = (python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
$env:ENQUIRY_DB = "fresh_demo.db"

python app.py
```

Use a fresh demonstration database. Preserve the original encryption key when reopening an existing encrypted database.

Application: http://127.0.0.1:5000/

Admin login: http://127.0.0.1:5000/admin/login

## Automated Testing

```powershell
python -m pytest -v
```

Latest recorded local results: 25 tests passed in 2.17 seconds.

The supplied dependency audit reported no known vulnerabilities in the scanned packages.

## Documentation

- Sprint 1 Scope Document
- Owner Summary
- Final Security Findings Report
- AI-use and Fact-check Log
- Developer Handover Note
- Security testing and dependency audit evidence

## Limitations

All testing was restricted to local environments and synthetic information. SMS delivery is simulated.

The original application is intentionally vulnerable and must never be deployed publicly.

The application requires further production security and privacy review before launch.

The two-minute demo video has not been included. Written findings and automated test evidence are provided instead.