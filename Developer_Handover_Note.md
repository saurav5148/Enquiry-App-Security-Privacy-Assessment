# Developer Handover Note

**Project:** Security and Privacy Check of an Enquiry App Before Launch  
**Prepared by:** Saurav Pandey  
**Stage:** Sprint 3 – Refine and Hand Off  
**Date:** 31 December 2026  
**Status:** Locally tested prototype – production approval pending

## 1. Project Overview

The application is a Flask-based enquiry management system for a fictional coaching institute. It collects student names, phone numbers and course preferences for admission-related communication.

The original application contained several security and privacy weaknesses. The revised implementation addresses the verified findings and introduces additional safeguards identified during local testing.

## 2. Technology Stack and Repository Files

**Technology stack:** Python, Flask, SQLite, Jinja2, Fernet encryption and pytest.

| File | Purpose |
|---|---|
| original_app.py | Vulnerable baseline for local comparison only |
| app.py | Revised application with security controls |
| test_security.py | Security and regression tests |
| test_withdrawal.py | Consent withdrawal tests |
| test_encryption.py | Encryption and key-handling tests |
| test_secrets.py | Hardcoded credential checks |
| encryption_test_results.txt | Latest recorded regression results |
| final_audit.json | Dependency audit results |
| Final_Security_Findings_Report.md | Detailed security assessment |
| Final_AI_Use_and_Fact_Check_Log.md | AI recommendations and verification history |
| Owner_Summary.md | Non-technical summary for the institute owner |

## 3. Local Setup Instructions

Open the repository folder in Visual Studio Code and create a Python virtual environment using PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install flask cryptography pytest
```

Configure the required environment variables using temporary local demonstration credentials:

```powershell
$env:FLASK_SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
$env:SMS_API_KEY = "dummy-local-key"
$env:ADMIN_PASSWORD = "LocalDemoOnly@2027!"
$env:ENQUIRY_ENCRYPTION_KEY = (.\.venv\Scripts\python.exe -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
$env:ENQUIRY_DB = "handover_demo.db"
```

Use a fresh demonstration database. Do not generate a replacement encryption key for an existing encrypted database, because previously encrypted records may become unreadable.

Start the application:

```powershell
.\.venv\Scripts\python.exe app.py
```

Local application: http://127.0.0.1:5000/

Administrative login: http://127.0.0.1:5000/admin/login

The SMS function is simulated and does not send external messages.

For reproducible testing, use the dependency versions recorded in the original audit or a verified dependency lock file.

## 4. Implemented Security Controls

- Parameterised SQL operations and safe template rendering.
- Environment-based credential configuration.
- Fernet encryption of names, phone numbers and course preferences.
- Password-protected administrative sessions and logout.
- CSRF protection, input validation and request-size limits.
- Enquiry, login and withdrawal rate limiting.
- Privacy notice and mandatory consent.
- Private withdrawal codes and administrative deletion.
- Request-triggered cleanup using a demonstration 90-day retention policy.
- Security response headers and removal of personal information from application logs.

## 5. Testing and Verification

With the required environment variables configured and all test files present, run:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

The latest supplied test report recorded 25 passing tests in 2.17 seconds. The final dependency audit reported no known vulnerabilities in the scanned packages.

These are historical local results and should be reproduced after any dependency, configuration or application changes.

The original application must never be deployed publicly. All comparison testing must use synthetic information and isolated local databases.

## 6. Outstanding Production Requirements

| Priority | Required action |
|---|---|
| High | Configure HTTPS and secure session cookies |
| High | Replace the shared admin password with individual staff accounts and access auditing |
| High | Protect encryption keys, credentials and backups |
| High | Establish a complete privacy notice, grievance channel and approved retention policy |
| High | Plan migration of any existing plaintext records into encrypted storage |
| Medium | Implement persistent rate limiting and SMS spending controls |
| Medium | Schedule automatic retention cleanup and backup deletion |
| Medium | Add session expiry, monitoring and recurring dependency audits |

The existing encryption key must be preserved securely. Key rotation requires a controlled re-encryption process. The current application does not provide an automatic plaintext migration or key-rotation workflow.

The institute must also assess applicable privacy obligations, including requirements concerning children's data.

## 7. Maintenance Guidelines

Run the regression suite after every significant change. Review dependencies regularly and investigate failed tests before releasing updates.

Never commit real credentials, encryption keys, personal information or production database files to the repository.

Use synthetic records for development and maintain separate development and production configurations.

## 8. Final Handover Recommendation

The revised application demonstrates meaningful security improvements supported by recorded local tests. However, the application is not yet approved for handling real student information.

The receiving developer should reproduce the tests, complete the outstanding production requirements and arrange an independent deployment security review before launch.