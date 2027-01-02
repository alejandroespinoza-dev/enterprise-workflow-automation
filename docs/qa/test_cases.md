
# Test Case Catalog

## Test Status Definitions

- Passed: verified against an executed test.
- Failed: actual behavior differs from expectations.
- Not Run: execution evidence is not available.
- Blocked: execution cannot proceed.

## Functional Test Cases

| ID | Component | Scenario | Expected Result |
| --- | --- | --- | --- |
| TC-001 | Dataset | Generate 100 records | Correct record count |
| TC-002 | Dataset | Repeat identical seed | Reproducible dataset |
| TC-003 | Reader | Import valid CSV | Records loaded |
| TC-004 | Reader | Import valid Excel | Records loaded |
| TC-005 | Reader | Missing input file | Controlled failure |
| TC-006 | Normalization | Invalid numeric value | Validation diagnostic |
| TC-007 | Normalization | Invalid date | Validation diagnostic |
| TC-008 | Validation | Valid financial record | Record accepted |
| TC-009 | Validation | Missing required field | BR-001 violation |
| TC-010 | Validation | Duplicate transaction ID | BR-002 violation |
| TC-011 | Validation | Invalid transaction ID | BR-003 violation |
| TC-012 | Validation | Invalid invoice number | BR-004 violation |
| TC-013 | Validation | Non-positive invoice amount | BR-005 violation |
| TC-014 | Validation | Invalid approved amount | BR-006 violation |
| TC-015 | Validation | Unsupported currency | BR-007 violation |
| TC-016 | Validation | Invalid transaction date | BR-008 violation |
| TC-017 | Validation | Due date before transaction | BR-009 violation |
| TC-018 | Validation | Invalid approval status | BR-010 violation |
| TC-019 | Validation | Invalid payment status | BR-011 violation |
| TC-020 | Validation | Invalid department | BR-012 violation |
| TC-021 | Validation | Missing approved document | BR-013 violation |
| TC-022 | Validation | Approved amount mismatch | BR-014 violation |
| TC-023 | Validation | Paid without approval | BR-015 violation |
| TC-024 | Validation | Multiple rule violations | All applicable violations recorded |
| TC-025 | Reporting | Generate Excel workbook | Readable workbook |
| TC-026 | Reporting | Required worksheets | Six worksheets available |
| TC-027 | Reporting | Blocked output directory | Controlled failure |
| TC-028 | Logging | Successful execution | Completion events recorded |
| TC-029 | Logging | Failed execution | Failure events recorded |
| TC-030 | Logging | Log rotation | Backup limit respected |
| TC-031 | Logging | Execution correlation | Consistent execution ID |
| TC-032 | Security | Sensitive metadata | Metadata excluded |
| TC-033 | Security | Sensitive exception message | Message sanitized |
| TC-034 | CLI | Invalid arguments | Exit code 2 |
| TC-035 | CLI | Missing dataset | Exit code 3 |
| TC-036 | CLI | Report generation failure | Exit code 6 |
| TC-037 | CLI | Successful execution | Exit code 0 |
| TC-038 | Configuration | Invalid YAML | Controlled failure |
| TC-039 | Security | Source dataset integrity | Original file unchanged |
| TC-040 | Security | Formula-like text in Excel | Stored safely as text |

## Execution Evidence

Individual automated test identifiers and
execution results are available in:

    output/qa/test-results.xml

The Test Execution Report records the
verified execution outcome.

Catalog entries are not automatically
considered passed without matching evidence.
