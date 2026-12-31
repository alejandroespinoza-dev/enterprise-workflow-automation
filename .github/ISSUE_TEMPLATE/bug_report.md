---
name: Bug Report
about: Report a defect or unexpected behavior
title: "[BUG] "
labels: bug
assignees: ''
---

## Bug Summary

<!--
Provide a clear and concise description of the defect.
-->

## Business Impact

<!--
Describe how the defect affects users, business processes,
data accuracy, system availability, or operational efficiency.
-->

## Affected Component

<!-- Select all applicable components. -->

- [ ] Frontend / User Interface
- [ ] Backend / Business Logic
- [ ] REST API
- [ ] Database
- [ ] Authentication / Authorization
- [ ] Data Processing
- [ ] Reporting / Analytics
- [ ] Automation Workflow
- [ ] Cloud Infrastructure
- [ ] CI/CD Pipeline
- [ ] Configuration
- [ ] Documentation
- [ ] Other

## Severity

<!-- Select the technical severity of the defect. -->

- [ ] Critical - System unavailable, severe data loss,
      or major functionality failure.
- [ ] High - Important functionality is unavailable
      or significantly affected.
- [ ] Medium - Functionality is affected, but a
      workaround may be available.
- [ ] Low - Minor functionality or usability issue.
- [ ] Cosmetic - Visual or formatting issue with
      minimal functional impact.

## Priority

<!--
Select the proposed urgency of the resolution.
The maintainer may adjust this during triage.
-->

- [ ] P0 - Immediate resolution required.
- [ ] P1 - High priority.
- [ ] P2 - Normal priority.
- [ ] P3 - Low priority.

## Environment

| Property | Details |
| --- | --- |
| Application Version | |
| Git Branch / Commit | |
| Operating System | |
| Runtime Version | |
| Browser and Version | |
| Database and Version | |
| Device | |
| Deployment Environment | |
| Additional Configuration | |

<!--
Mark non-applicable fields as N/A.
Do not include credentials or sensitive configuration.
-->

## Preconditions

<!--
Describe any conditions that must be satisfied
before reproducing the defect.

Examples:

- User is authenticated.
- Required permissions are assigned.
- A specific dataset is available.
- A particular configuration is enabled.
-->

## Steps to Reproduce

1.
2.
3.
4.

## Expected Behavior

<!--
Describe what should happen according to the
requirements or acceptance criteria.
-->

## Actual Behavior

<!--
Describe what actually happens when the defect occurs.
Include relevant error messages when available.
-->

## Reproducibility

- [ ] Always reproducible
- [ ] Frequently reproducible
- [ ] Intermittent
- [ ] Occurred once
- [ ] Unable to reproduce consistently

## Test Data

<!--
Provide the minimum synthetic or authorized test data
required to reproduce the defect.

Never include real customer information, financial
records, credentials, or confidential business data.
-->

## Evidence

### Screenshots or Recordings

<!--
Attach screenshots or recordings that demonstrate
the unexpected behavior.

Remove sensitive information before uploading.
-->

### Error Logs

<!--
Provide relevant sanitized error messages or logs.

Do not include passwords, tokens, connection strings,
personal information, or confidential data.
-->

### Test Execution Results

<!--
Include failed test names, relevant commands,
or links to automated test results when applicable.
-->

## Regression Information

- [ ] The functionality worked in a previous version.
- [ ] The defect exists in a newly implemented feature.
- [ ] The defect was identified after a recent change.
- [ ] The previous behavior is unknown.

### Last Known Working Version

<!--
Specify the last version or commit where the
functionality worked correctly, if known.
-->

## Related Issues and Requirements

<!--
Link related issues, pull requests, requirements,
test cases, or documentation.

Examples:

Related to #123
Related PR: #456
Requirement: REQ-001
Test Case: TC-001
-->

## Temporary Workaround

<!--
Describe any available workaround that reduces
the impact of the defect.

Write "None identified" if no workaround is available.
-->

## Suggested Solution

<!--
Optional: Describe a possible technical solution
or mitigation.

Do not present an unverified hypothesis as a
confirmed root cause.
-->

## Root Cause Analysis

<!--
To be completed during investigation.

Document:

- Confirmed root cause.
- Affected components.
- Contributing factors.
- Supporting evidence.
- Reason the defect was not detected earlier.

Use "Pending investigation" until the cause
has been verified.
-->

## Resolution and Validation

<!--
To be completed by the developer or maintainer
during defect resolution.
-->

### Resolution Details

<!-- Describe the implemented correction. -->

### Related Pull Request

<!-- Link the pull request containing the fix. -->

### Verification Results

<!--
Document the environment, test cases, and results
used to verify the correction.
-->

### Resolution Checklist

- [ ] Defect has been reproduced.
- [ ] Root cause has been investigated.
- [ ] Correction has been implemented.
- [ ] Relevant regression tests have been added or updated.
- [ ] Expected behavior has been verified.
- [ ] Applicable automated tests pass.
- [ ] Security and privacy impact has been reviewed.
- [ ] Relevant documentation has been updated.
- [ ] CHANGELOG.md has been updated when applicable.
- [ ] Related pull request has been reviewed.
- [ ] Resolution evidence has been documented.

## Reporter Checklist

<!-- Complete before submitting the report. -->

- [ ] I have reviewed existing issues for duplicates.
- [ ] I have provided sufficient reproduction details.
- [ ] I have described expected and actual behavior.
- [ ] I have included relevant environment information.
- [ ] I have removed sensitive information from the report.
- [ ] This report does not publicly disclose a security vulnerability.

## Security Notice

Potential security vulnerabilities must be reported
privately according to the repository's SECURITY.md.

Do not use public GitHub Issues to disclose sensitive
security findings.

## Additional Information

<!--
Include any additional context that may assist
with investigation and resolution.
-->
