# Security and Privacy Assessment Report

**Project:** Security and Privacy Check of an Enquiry App Before Launch  
**Prepared by:** Saurav Pandey  
**Stage:** Sprint 3 – Refine and Hand Off  
**Date:** 31 December 2026

## 1. Executive Summary

This assessment evaluates the security and privacy of a fictional coaching institute's enquiry application developed using Python, Flask and SQLite. The application collects student names, phone numbers and course preferences to support admission-related communication.

The objective was to independently verify six claims made by an AI-generated security review, identify additional vulnerabilities, implement appropriate corrections and validate the improvements through local testing.

The assessment identified unsafe SQL construction, embedded credentials, insecure administrative access, unsafe template rendering, insufficient privacy controls and unrestricted enquiry submissions.

The revised application introduces encrypted storage, secure database operations, password-based administrative authentication, consent management, withdrawal codes, retention controls and request validation.

The latest recorded regression test run completed successfully with 25 passing tests in 2.17 seconds. However, these results demonstrate improvements in the local prototype rather than complete production security or legal compliance.

## 2. Scope and Testing Methodology

The assessment was restricted to the supplied fictional application and its locally reconstructed implementation. No live institute website, external database or production SMS service was accessed.

Testing was performed using Python, Flask, SQLite, pytest, PowerShell and Visual Studio Code. Synthetic student details were used throughout the verification process.

The methodology included source-code inspection, manual vulnerability reproduction, comparison of original and patched behaviour, automated regression testing, credential inspection and dependency auditing.

ChatGPT assisted with verification planning, code improvements, test development and documentation. AI recommendations were evaluated against observed behaviour and technical references instead of being accepted automatically.

Severity classifications are qualitative assessments based on potential impact and exposure.

## 3. Verification of AI Security Findings

### S1 – Unsafe SQL Construction

**Severity:** High  
**AI verdict:** Incorrect

The AI review claimed that Python f-strings automatically escape quotes when used with SQLite.

The original application directly inserted user-controlled values into SQL statements. A local test using the synthetic name Test O'Neil produced an HTTP 500 response and an SQLite syntax error. An apostrophe in the administrative search also caused an error.

The patched application uses parameterised SQL statements for inserting records. Administrative course searches now operate on decrypted values in Python rather than constructing SQL from user input.

The same apostrophe-containing name was accepted successfully by the patched application.

**Verification:** test_sql_apostrophe and test_admin_search_quotes passed.

The evidence demonstrates unsafe SQL construction in the original application. Unauthorised extraction or modification of records was not demonstrated.

### S2 – Hardcoded Application Credentials

**Severity:** High  
**AI verdict:** Correct

The original application contained a fixed Flask secret, an example SMS API credential and a shared administrative access key.

Embedding credentials in source code increases exposure when files are shared, published or accessed by unauthorised individuals.

The revised application loads its Flask signing secret, SMS credential, administrative password and encryption key through environment variables.

**Verification:** test_secrets_configuration and test_no_hardcoded_secrets passed. The encryption tests also confirmed rejection of missing and incorrect encryption keys.

Production credentials must be generated securely, protected separately from source code and rotated whenever exposure is suspected.

### S3 – MD5 Hashing of Phone Numbers

**Severity:** High if adopted  
**AI verdict:** Incorrect

The AI recommended hashing phone numbers with MD5 as a privacy compliance measure.

A local demonstration confirmed that hashing the same synthetic phone number produced the same digest. Predictable identifiers may therefore be vulnerable to guessing and matching.

Additionally, irreversible hashing would prevent counsellors from retrieving phone numbers for legitimate admission callbacks.

The final application instead uses Fernet authenticated encryption for student names, phone numbers and course preferences. Authorised application functionality can decrypt these fields when required.

**Verification:** test_original_plaintext_fixed_ciphertext, test_encrypted_search and test_wrong_key_rejected passed.

Encryption reduces exposure from direct database inspection but does not protect against every compromise, particularly when an attacker obtains the encryption key or administrative access.

### S4 – Mandatory AES-256 Under the DPDP Act

**Severity:** Medium  
**AI verdict:** Incorrect

The AI claimed that the Digital Personal Data Protection Act, 2023, requires all personal information to be encrypted using AES-256.

Section 8(5) of the Act requires reasonable security safeguards to prevent personal data breaches. It does not specify AES-256 as a mandatory encryption algorithm in that subsection.

Section 5(1) addresses notice requirements, Section 6(1) addresses valid consent, and Section 8(7) addresses erasure when consent is withdrawn or the stated purpose is no longer served, subject to applicable legal retention requirements.

The revised application includes a privacy notice, affirmative consent, encrypted storage, withdrawal functionality and a demonstration retention period of 90 days.

**Verification:** Privacy notice, consent, withdrawal, retention and encryption tests passed.

These technical improvements do not establish complete legal compliance. Applicable rules, commencement provisions and institutional obligations require separate assessment.

### S5 – Missing Rate Limiting

**Severity:** High  
**AI verdict:** Correct

The original application accepted repeated enquiry submissions without an effective request limit.

The automated comparison confirmed that six consecutive submissions were accepted by the original application. Such behaviour could create unwanted database records and potentially increase SMS expenses in a production environment.

The patched application allows five enquiry requests per IP address within 60 seconds and rejects the sixth request with HTTP 429.

**Verification:** test_rate_limiting passed.

The current limiter operates in application memory. A production deployment should use persistent, shared rate limiting, monitoring and SMS spending controls.

### S6 – Unsafe HTML and Template Rendering

**Severity:** High  
**AI verdict:** Incorrect

The AI claimed that Flask automatically prevents cross-site scripting in the original application.

However, the application inserted stored user values directly into dynamically constructed template source.

A harmless HTML heading submitted during local testing appeared as raw markup in the original administrative response. This demonstrated HTML injection, although JavaScript execution was not tested.

The patched application uses a constant Jinja template and passes user-controlled values separately. Restrictive browser security headers provide additional protection.

**Verification:** test_html_escaping passed. The patched response contained escaped HTML rather than the original raw heading markup.

The original construction also suggests a server-side template injection concern, which was not separately reproduced.

## 4. Additional Security Findings Missed by AI

### M1 – Shared Administrative Access Link

**Severity:** High

The original administrative page relied on a shared key included in the URL. Anyone possessing that link could potentially access enquiry records.

The patched application replaces URL-based authentication with password-protected sessions, login rate limiting and logout functionality.

**Verification:** The original link returned HTTP 200, while the patched application rejected it with HTTP 403. Administrative login tests passed.

Individual staff accounts and access auditing remain necessary before production deployment.

### M2 – Personal Information in Application Logs

**Severity:** High

The original logging statement recorded student names, phone numbers and course preferences.

The revised application records a generic enquiry event without including these personal details.

**Verification:** test_personal_data_logging confirmed that synthetic personal information appeared in the original logs but not in the patched logs.

External service logs and production logging configurations require separate review.

### M3 – Missing Consent, Withdrawal and Retention Controls

**Severity:** High

The original application collected personal information without a clear privacy notice, affirmative consent or a defined deletion process.

The revised application requires consent and generates a private withdrawal code. Only a SHA-256 digest of that randomly generated code is stored. A valid withdrawal code deletes the associated enquiry.

Records older than the demonstration retention period of 90 days are removed during request-triggered cleanup. Authorised administrators can also delete individual records.

**Verification:** Consent, retention, deletion and five withdrawal-related tests passed.

The institute must approve its actual retention policy, establish a grievance channel and arrange scheduled deletion and backup management.

### M4 – Insufficient Request Validation

**Severity:** Medium

The original application accepted invalid phone values and submissions without CSRF protection.

The revised application validates phone number format, limits field lengths and request sizes, and checks session-bound CSRF tokens.

**Verification:** test_phone_validation and test_csrf_protection passed.

Format validation does not establish phone ownership, and further production abuse-prevention testing is recommended.

## 5. Final Testing and Dependency Audit

The supplied verification records show progressive improvement across three test stages:

| Testing stage | Result |
|---|---|
| Initial regression testing | 15 tests passed |
| Revised security and withdrawal testing | 21 tests passed |
| Final encryption and security testing | 25 tests passed |

The latest recorded execution completed in 2.17 seconds with no reported test failures.

The final dependency audit reported no known vulnerabilities in the scanned packages, including Flask, cryptography, Jinja2 and Werkzeug.

These results are limited to the supplied test cases and dependency audit. They do not represent a comprehensive penetration test or guarantee that unknown vulnerabilities are absent.

## 6. Outstanding Production Requirements

Before collecting real student information, the institute and developer should implement:

- HTTPS and secure production session-cookie settings.
- Individual administrative accounts and access auditing.
- Secure encryption-key storage, rotation and protected backups.
- Scheduled retention cleanup and persistent rate limiting.
- A complete privacy notice, grievance process and assessment of requirements concerning children's data.
- Independent deployment testing and recurring dependency reviews.

The SMS function remains a local simulation. Real SMS integration, delivery behaviour and associated costs have not been verified.

## 7. Final Recommendation

The revised enquiry application demonstrates substantial improvements over the original implementation. All 25 tests in the latest supplied regression report passed, and the dependency audit reported no known vulnerabilities.

The investigation also demonstrates why AI-generated security recommendations require independent verification. Two original recommendations were supported, while four were incorrect or unsuitable as stated.

The application should be considered a locally tested security prototype rather than a production-approved system. Launch with real student information should remain on hold until the outstanding operational, deployment and privacy requirements are addressed.

## 8. References and Supporting Evidence

- Python SQLite documentation: https://docs.python.org/3/library/sqlite3.html
- Python hashlib documentation: https://docs.python.org/3/library/hashlib.html
- Flask templating documentation: https://flask.palletsprojects.com/en/stable/templating/
- Fernet documentation: https://cryptography.io/en/latest/fernet/
- Digital Personal Data Protection Act, 2023: https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf
- Local evidence: original_app.py, app.py, test_security.py, test_withdrawal.py, test_encryption.py, test_secrets.py, verification_results.txt, revised_test_results.txt, encryption_test_results.txt and final_audit.json.

The documentation links support further technical and legal review. The recorded local test results are the primary evidence of application behaviour.