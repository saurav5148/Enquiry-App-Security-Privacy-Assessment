# Security and Privacy Review – Owner Summary

**Project:** Coaching Institute Enquiry Application  
**Prepared by:** Saurav Pandey  
**Date:** 31 December 2026

### 1. Three Major Security Risks

**Unauthorised access to student information:** The original application used a shared administrative link that could expose student names, phone numbers and course preferences to unauthorised individuals.

**Unsafe handling of form submissions:** The original application did not safely handle information entered into the enquiry form. This could cause application failures, database manipulation or unsafe content appearing on the administrative page.

**Inadequate protection of personal information:** Student details were stored without encryption, included in application logs and retained indefinitely without a clear consent or deletion process.

### 2. Security Improvements Completed

- Replaced the shared administrative link with password-protected login.
- Corrected unsafe database queries and page rendering.
- Added encryption for student names, phone numbers and course preferences.
- Removed embedded credentials and personal information from application logging.
- Added consent, withdrawal codes, record deletion and a demonstration 90-day retention policy.
- Introduced submission limits and additional form security checks.

The latest recorded local test run passed all 25 automated tests in 2.17 seconds. The supplied dependency audit reported no known vulnerabilities in the scanned packages. Testing used synthetic information, and no live SMS messages were sent.

### 3. Three Actions Required from the Institute

1. **Control staff access:** Provide individual staff accounts, restrict access to authorised counsellors and discontinue sharing administrative credentials through WhatsApp.
2. **Approve a privacy policy:** Decide how long enquiry information should be retained, establish a consent withdrawal and grievance process, and review applicable privacy obligations.
3. **Ensure secure deployment:** Ask the developer to configure HTTPS, protect encryption keys and backups, schedule automatic deletion and establish ongoing security monitoring.

### 4. Final Launch Recommendation

The revised application demonstrates significant security improvements. However, successful local tests do not guarantee production security or legal compliance. Launch with real student information should remain on hold until the outstanding deployment, access control and privacy requirements are completed and independently reviewed.