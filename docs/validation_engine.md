
# Financial Validation Engine

## 1. Overview

The financial validation engine processes structured financial
datasets and identifies business rule violations using
configurable validation strategies.

## 2. Processing Workflow

```mermaid
flowchart TD
    A[CSV or Excel Dataset] --> B[Dataset Reader]
    B --> C[Schema Verification]
    C --> D[Record Normalization]
    D --> E[Individual Business Rules]
    D --> F[Duplicate Detection]
    E --> G[Aggregate Validation Results]
    F --> G
    G --> H[Valid Records]
    G --> I[Invalid Records]
    G --> J[Validation Statistics]
```

## 3. Supported Business Rules

| Rule | Description |
| --- | --- |
| BR-001 | Required financial fields |
| BR-002 | Duplicate transaction identifiers |
| BR-003 | Transaction identifier format |
| BR-004 | Invoice identifier format |
| BR-005 | Positive numeric invoice amount |
| BR-006 | Numeric and nonnegative approved amount |
| BR-007 | Supported currency |
| BR-008 | Valid transaction date |
| BR-009 | Valid and consistent due date |
| BR-010 | Supported approval status |
| BR-011 | Supported payment status |
| BR-012 | Recognized business department |
| BR-013 | Required approval documentation |
| BR-014 | Consistent approved and invoice amounts |
| BR-015 | Approval required for paid records |

## 4. Configuration

Business rules are configured through:

    config/validation_rules.yaml

Each rule supports configurable activation and severity.

Allowed values and identifier patterns are defined in the
validation configuration section.

Pydantic validates configuration structure before processing.

## 5. Validation Strategy

The engine uses independent record-level validation
strategies and dataset-level duplicate detection.

All enabled applicable rules are evaluated.

A record is invalid when at least one enabled rule reports
a violation.

Missing values are handled by required-field validation.

Dependent rules avoid comparisons when prerequisite
financial values are invalid.

## 6. Duplicate Detection

Transaction identifiers are normalized before validation.

A frequency index is constructed using collections.Counter.

All records sharing a nonempty duplicate transaction
identifier are flagged.

Duplicate detection has expected linear time complexity.

## 7. Data Normalization

Supported normalization includes:

- Whitespace removal.
- Identifier and currency capitalization.
- Status capitalization.
- ISO date conversion.
- Decimal financial amount conversion.
- Empty value normalization.

Invalid values are preserved for business validation.

Nonfinite numeric values are rejected by financial rules.

## 8. Usage

Validate a CSV dataset:

    python scripts/validate_dataset.py --input data/samples/financial_records_100_seed_42_errors_0p2.csv

Validate an Excel dataset:

    python scripts/validate_dataset.py --input data/samples/financial_records_100_seed_42_errors_0p2.xlsx

Use a custom configuration:

    python scripts/validate_dataset.py --input records.csv --config custom_rules.yaml

## 9. Validation Metrics

Each validation run provides:

- Unique execution identifier.
- Total records.
- Valid records.
- Invalid records.
- Total validation exceptions.
- Validation success rate.
- Rule violation statistics.
- Validation execution time.

Validation execution time excludes file ingestion,
normalization, and report generation.

## 10. Testing

Automated tests cover configuration, file readers,
normalization, individual rules, duplicate detection,
multiple violations, and end-to-end validation.

Synthetic anomaly manifests provide known injected
scenarios for integration testing.

All expected injected anomalies must be detected.

## 11. Limitations

- Supported input formats are CSV and XLSX.
- Monetary input uses decimal notation without thousands separators.
- The initial date format is ISO YYYY-MM-DD.
- Source row numbers represent logical record positions.
- Input datasets are processed in memory.
- Excel formulas are read using cached values when available.
- Excel report generation is implemented in a subsequent stage.
- Formal performance benchmarks are pending.
