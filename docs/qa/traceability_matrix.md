
# Requirements Traceability Matrix

## 1. Purpose

Establish traceability between functional
requirements, business rules, and automated
verification evidence.

## 2. Functional Requirements

| Requirement | Description | Related Test Cases | Verification |
| --- | --- | --- | --- |
| FR-001 | Excel ingestion | TC-004 | Pending review |
| FR-002 | CSV ingestion | TC-003 | Pending review |
| FR-003 | Schema validation | TC-009 | Pending review |
| FR-004 | Data normalization | TC-006, TC-007 | Pending review |
| FR-005 | Business rule validation | TC-009 to TC-023 | Pending review |
| FR-006 | Duplicate detection | TC-010 | Pending review |
| FR-007 | Multiple error detection | TC-024 | Pending review |
| FR-008 | Record classification | TC-008, TC-024 | Pending review |
| FR-009 | Exception reporting | TC-024, TC-026 | Pending review |
| FR-010 | Excel report generation | TC-025, TC-026, TC-027 | Pending review |
| FR-011 | Summary statistics | Additional metric assertions required | Pending review |
| FR-012 | Operational logging | TC-028 to TC-031 | Pending review |
| FR-013 | Synthetic dataset generation | TC-001, TC-002 | Pending review |
| FR-014 | YAML configuration | TC-038 | Pending review |
| FR-015 | Command-line execution | TC-034 to TC-037 | Pending review |
| FR-016 | Execution timing | Additional timing assertions required | Pending review |

## 3. Business Rules

| Rule | Test Case | Priority |
| --- | --- | --- |
| BR-001 | TC-009 | High |
| BR-002 | TC-010 | High |
| BR-003 | TC-011 | Medium |
| BR-004 | TC-012 | Medium |
| BR-005 | TC-013 | High |
| BR-006 | TC-014 | High |
| BR-007 | TC-015 | High |
| BR-008 | TC-016 | Medium |
| BR-009 | TC-017 | Medium |
| BR-010 | TC-018 | High |
| BR-011 | TC-019 | Medium |
| BR-012 | TC-020 | Medium |
| BR-013 | TC-021 | High |
| BR-014 | TC-022 | High |
| BR-015 | TC-023 | High |

## 4. Verification Criteria

A requirement is considered verified only
when relevant automated test identifiers
and successful execution evidence have
been reviewed.

Worksheet existence alone does not prove
that worksheet contents are correct.

## 5. Traceability Metrics

Mandatory requirement coverage:

    Verified mandatory requirements / 16 * 100

Business rule verification:

    Verified business rules / 15 * 100

Code coverage and requirement coverage
are separate quality indicators.

## 6. Evidence

- Automated test source files.
- JUnit XML execution results.
- Coverage reports.
- Quality gate summary.
- Test Execution Report.
