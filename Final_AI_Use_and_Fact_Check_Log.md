# AI-use and Fact-check Log

**Project:** Security and Privacy Check of an Enquiry App Before Launch  
**Prepared by:** Saurav Pandey  
**Stage:** Sprint 3 – Refine and Hand Off  
**Date:** 31 December 2026

## 1. Tools Used

- ChatGPT – Security analysis, verification planning, code assistance, test development and documentation.
- Visual Studio Code – Application development and code inspection.
- Python and Flask – Application implementation.
- SQLite – Local database management.
- PowerShell – Local commands and verification.
- pytest – Automated security and regression testing.
- Cryptography (Fernet) – Authenticated encryption of personal information.
- Dependency auditing – Identification of known vulnerabilities in installed packages.

No Claude or Gemini usage is claimed because no corresponding interaction records are available.

## 2. AI Prompt and Activity Record

The following entries summarise the recorded interaction and are not verbatim prompt transcripts.

| Activity | AI assistance | Verification and outcome |
|---|---|---|
| Initial security assessment | Suggested a verification plan for S1–S6 | Original application inspected and tested locally |
| SQL security | Suggested apostrophe-based input checks and parameterised queries | Original request failed; patched request succeeded |
| Credential security | Recommended environment variables | Source inspection and configuration tests |
| HTML security | Suggested harmless markup testing and static templates | Raw markup reproduced in original; escaped in patched version |
| Administrative access | Recommended password-based authentication | Original shared link accepted; patched link rejected |
| Privacy controls | Suggested consent, deletion and retention features | Automated privacy tests passed |
| Consent withdrawal | Assisted with withdrawal-code functionality | Five withdrawal-related tests passed |
| Data encryption | Assisted with Fernet encryption and key handling | Four encryption-related tests passed |
| Dependency review | Assisted with dependency auditing | Final audit reported no known vulnerabilities |
| Final documentation | Assisted with refining reports and owner summary | Claims compared against supplied code and test evidence |

## 3. Verification of Original AI Claims

### S1 – SQL Queries Are Automatically Safe

**Verdict:** Incorrect.

The original AI review claimed that Python f-strings automatically escape quotes when used with SQLite.

A local submission containing an apostrophe caused an SQLite syntax error and HTTP 500 response. The patched application accepted the same input using parameterised database operations.

Administrative search was also corrected to avoid constructing SQL from user input.

**Evidence:** test_sql_apostrophe and test_admin_search_quotes.

**Decision:** Reject the original claim and implement safe database operations.

**Reference:** https://docs.python.org/3/library/sqlite3.html

### S2 – Move Credentials into Environment Variables

**Verdict:** Correct.

Source inspection identified embedded credentials in the original application. The revised implementation loads its signing secret, SMS credential, administrative password and encryption key through environment variables.

**Evidence:** test_secrets_configuration and test_no_hardcoded_secrets.

**Decision:** Accept the recommendation, with additional production requirements for credential rotation and secure storage.

### S3 – Hash Phone Numbers Using MD5

**Verdict:** Incorrect as a privacy compliance recommendation.

A local demonstration showed that hashing the same synthetic phone number produced a matching digest. This demonstrates deterministic matching, not recovery of an unknown phone number.

MD5 hashing would also prevent legitimate retrieval of phone numbers for counselling callbacks.

The final application uses Fernet authenticated encryption for names, phone numbers and course preferences.

**Evidence:** test_original_plaintext_fixed_ciphertext, test_encrypted_search and test_wrong_key_rejected.

**Decision:** Reject MD5 as the proposed privacy solution and implement reversible authenticated encryption with protected keys.

**References:**

https://docs.python.org/3/library/hashlib.html

https://cryptography.io/en/latest/fernet/

### S4 – DPDP Act Requires AES-256

**Verdict:** Incorrect.

Section 8(5) of the Digital Personal Data Protection Act, 2023, requires “reasonable security safeguards to prevent personal data breach.” It does not prescribe AES-256 in that subsection.

Sections 5(1), 6(1) and 8(7) were also identified as relevant to notice, consent and erasure.

The application introduces encryption, consent, withdrawal and deletion controls. These features do not establish complete legal compliance.

**Decision:** Reject the unsupported algorithm mandate. Implement reasonable safeguards and recommend separate legal review.

**Reference:** Official Digital Personal Data Protection Act, 2023.

https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf

### S5 – Add Rate Limiting

**Verdict:** Correct.

Repeated local submissions were accepted by the original application. The patched version permits five requests per IP address within 60 seconds and rejects the sixth with HTTP 429.

**Evidence:** test_rate_limiting.

**Decision:** Accept the recommendation. Persistent rate limiting remains a production requirement.

### S6 – Flask Automatically Prevents XSS

**Verdict:** Incorrect.

Harmless HTML markup appeared unescaped in the original administrative response because user information was inserted into template source.

The revised application passes values separately into a constant Jinja template.

**Evidence:** test_html_escaping.

**Decision:** Reject the original claim and correct template rendering. The test demonstrates HTML injection and escaping behaviour, not executed JavaScript.

**Reference:** https://flask.palletsprojects.com/en/stable/templating/

## 4. Security Issues Missed by the Original AI Review

| Missed issue | Correction | Verification |
|---|---|---|
| Shared administrative key in URL | Password-protected sessions | Old URL rejected with HTTP 403 |
| Personal information in logs | Generic logging messages | Personal-data logging test passed |
| Missing privacy notice | Purpose-specific notice | Privacy notice test passed |
| Missing consent | Mandatory affirmative consent | Consent test passed |
| Indefinite data retention | Demonstration 90-day policy | Retention test passed |
| Missing deletion and withdrawal | Admin deletion and private withdrawal codes | Deletion and withdrawal tests passed |
| Missing CSRF protection | Session-bound CSRF tokens | CSRF test passed |
| Invalid input acceptance | Server-side input validation | Phone validation test passed |

The original template construction also suggests a server-side template injection concern. This was not separately reproduced and is not claimed as a demonstrated exploit.

## 5. Final Verification Record

| Verification stage | Recorded result |
|---|---|
| Initial regression testing | 15 passed in 1.06 seconds |
| Revised security testing | 21 passed in 1.62 seconds |
| Final security and encryption testing | 25 passed in 2.17 seconds |
| Final dependency audit | No known vulnerabilities reported in scanned packages |

Supporting evidence includes:

- verification_results.txt
- revised_test_results.txt
- encryption_test_results.txt
- final_audit.json
- Original and patched application source code
- Automated security, withdrawal, encryption and credential tests

## 6. AI Accountability and Limitations

AI assistance was used to accelerate analysis, implementation and documentation. Recommendations were not treated as automatically correct.

The original six AI findings resulted in two supported recommendations and four rejected or corrected claims.

Testing was restricted to the local application and temporary databases containing synthetic information. No live website or external SMS service was tested.

The recorded automated results demonstrate specific security improvements but do not guarantee complete security. Some tests compare original and patched behaviour, while others verify features in the patched version only.

The documentation references support technical and legal review. They should not be interpreted as evidence that every referenced page was independently examined by the learner.

The final reports were refined using existing evidence rather than a newly executed independent test run.

## 7. Remaining Requirements

Before production deployment, the institute should arrange HTTPS, individual staff accounts, secure session settings, protected encryption keys, scheduled data deletion, persistent rate limiting, protected backups and independent security review.

The institute must also approve its privacy notice, retention policy and grievance process.

The application remains a locally tested security prototype. Production readiness and legal compliance have not been certified.

## 8. Conclusion

This project demonstrates the importance of verifying AI-generated security recommendations through source inspection, controlled local testing and appropriate documentation.

AI was used as an assistance tool, while recorded evidence formed the basis of the final security findings and recommendations.