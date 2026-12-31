
# Automated Excel Reporting

## 1. Overview

The Excel reporting module transforms structured financial
validation results into professional operational reports.

The module uses OpenPyXL to generate XLSX workbooks without
requiring Microsoft Excel to be installed on the execution
environment.

## 2. Architecture

The reporting module implements the ReportGenerator
contract defined in the application layer.

```mermaid
flowchart TD
    A[Financial Dataset] --> B[Validation Workflow]
    B --> C[Batch Validation Result]
    C --> D[Reporting Workflow]
    D --> E[Excel Report Generator]
    E --> F[Financial Validation Workbook]
```

The report generator consumes existing validation results
without reexecuting business rules.

## 3. Workbook Structure

| Worksheet | Purpose |
| --- | --- |
| Summary | Executive KPIs and charts |
| Valid Records | Records without rule violations |
| Invalid Records | Records with business rule violations |
| Exceptions | Individual validation issues |
| Rule Statistics | Aggregated violations by rule |
| Audit Log | Execution and report metadata |

## 4. Report Features

- Corporate workbook styling.
- Executive summary indicators.
- Native Excel charts.
- Frozen table headers.
- Automatic column filters.
- Financial and date formatting.
- Severity-based exception highlighting.
- Unique report filenames.
- Automatic output directory creation.

## 5. Usage

Generate a report from a CSV dataset:

    python scripts/generate_report.py --input data/samples/financial_records_100_seed_42_errors_0p2.csv

Generate a report from an Excel dataset:

    python scripts/generate_report.py --input data/samples/financial_records_100_seed_42_errors_0p2.xlsx

Specify a custom output directory:

    python scripts/generate_report.py --input records.csv --output-dir output/custom

## 6. Report Metrics

The report includes:

- Total records.
- Valid records.
- Invalid records.
- Total exceptions.
- Validation rate.
- Validation execution time.
- Violations by business rule.
- Affected records by business rule.

A record can contain multiple exceptions.

Affected record percentages across different rules may
overlap and should not be added together.

## 7. Security and Data Integrity

Untrusted textual values are written as literal Excel
strings to prevent formula injection.

The original financial dataset remains unchanged.

Reports are generated using temporary files before
publication to the final destination.

Existing report files are not intentionally overwritten.

All demonstration datasets contain synthetic information.

## 8. Testing

Automated tests verify workbook structure, report metrics,
record classification, exception counts, rule statistics,
report creation, and formula injection prevention.

Integration tests reconcile workbook contents against
the original validation results.

## 9. Limitations

- XLSX is the only supported report format.
- Workbook generation uses in-memory worksheets.
- Large datasets may require significant memory.
- Excel numeric precision is limited.
- Extremely long text values are truncated.
- Report publication requires filesystem hard-link support.
- Audit Log currently contains execution metadata.
- Centralized application logging is pending.
- Formal reporting performance benchmarks are pending.

## 10. Future Improvements

- Streaming report generation for large datasets.
- Additional report formats.
- Configurable report layouts.
- Detailed execution audit events.
- Reporting performance optimization.
