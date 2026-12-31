
# Synthetic Financial Data

## 1. Overview

Enterprise Workflow Automation uses independently generated
synthetic financial datasets to simulate corporate financial
verification workflows.

No production financial information, confidential employer
records, or real customer datasets are required.

## 2. Generation Strategy

The synthetic data generator uses Faker and Python's random
module to produce reproducible financial records.

Financial amounts are generated using Decimal arithmetic
and exported as text for subsequent normalization.

The generation process consists of:

1. Creating a synthetic vendor catalog.
2. Generating baseline financial records.
3. Selecting records for anomaly injection.
4. Applying controlled business rule violations.
5. Exporting CSV and Excel datasets.
6. Exporting an anomaly manifest in JSON format.

## 3. Data Dictionary

| Field | Description | Example |
| --- | --- | --- |
| transaction_id | Unique transaction identifier | TXN-000001 |
| invoice_number | Invoice identifier | INV-000001 |
| vendor_id | Synthetic vendor identifier | VND-001 |
| vendor_name | Synthetic vendor name | Synthetic Vendor |
| department | Responsible business department | Finance |
| transaction_date | Transaction date | 2026-05-15 |
| due_date | Invoice due date | 2026-06-15 |
| currency | Currency code | USD |
| invoice_amount | Original invoice amount | 1500.00 |
| approved_amount | Approved financial amount | 1500.00 |
| approval_status | Financial approval status | Approved |
| document_reference | Supporting document identifier | DOC-000001 |
| payment_status | Payment status | Paid |
| processed_by | Synthetic processor identifier | USR-001 |

## 4. Supported Dataset Sizes

| Records | Purpose |
| --- | --- |
| 100 | Development and manual inspection |
| 1,000 | Functional testing |
| 10,000 | Performance evaluation |
| 100,000 | Large-scale processing evaluation |

## 5. Controlled Anomaly Injection

The generator supports scenarios associated with the fifteen
initial business rules defined in the system requirements.

The configured error rate determines the proportion of records
directly selected for anomaly injection.

Each selected record receives one primary anomaly.

Some anomalies may cause additional business rule violations.
Duplicate transactions may also affect unmodified reference
records.

The anomaly manifest is not an exhaustive list of every
possible validation issue.

## 6. Reproducibility

The generator accepts a configurable random seed.

The default seed is 42.

Identical configurations are expected to produce equivalent
records when executed with the same generator implementation
and dependency versions.

The date generation period is fixed to 2026.

Excel file metadata may differ between executions even when
the underlying records are equivalent.

## 7. Usage

Generate a dataset:

    python scripts/generate_dataset.py --records 1000 --error-rate 0.10 --seed 42 --format both

Generate a clean dataset:

    python scripts/generate_dataset.py --records 1000 --error-rate 0 --seed 42 --format csv

Generate a large-scale dataset:

    python scripts/generate_dataset.py --records 100000 --error-rate 0.10 --seed 42 --format both

Display available arguments:

    python scripts/generate_dataset.py --help

## 8. Output Formats

- CSV: UTF-8 with BOM, comma-separated records.
- Excel: XLSX workbook containing financial records.
- JSON: Generation configuration and injected anomaly manifest.

Source row numbering starts at 2 because the first row
contains column headers.

## 9. Repository Storage Policy

Small demonstration datasets are stored in data/samples.

Larger generated datasets are stored in data/synthetic
and excluded from version control.

All generated datasets can be recreated locally using
the generation script.

## 10. Testing Strategy

Automated tests verify:

- Dataset size.
- Configuration boundaries.
- Reproducibility.
- Required field structure.
- Controlled anomaly counts.
- Business rule scenario coverage.
- Baseline financial consistency.
- Manifest accuracy.
- Duplicate transaction references.
- CSV and Excel export equivalence.

## 11. Limitations

The generated data simulates financial verification workflows
and does not represent actual corporate financial distributions.

Synthetic vendor names may coincidentally resemble real
organizations.

Generation time is not equivalent to validation engine
processing time.

Business rule detection accuracy will be evaluated after
the validation engine is implemented.
