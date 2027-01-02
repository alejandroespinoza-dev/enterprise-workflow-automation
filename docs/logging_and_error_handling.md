
# Logging and Error Handling

## 1. Overview

Enterprise Workflow Automation implements centralized
operational logging and controlled error handling to
improve reliability, maintainability, and execution
traceability.

The implementation uses the Python standard logging
library without additional external dependencies.

## 2. Logging Architecture

The application uses two logging handlers:

- Console handler for human-readable operational events.
- Rotating file handler for structured JSON Lines events.

Logging configuration is centralized in the infrastructure
layer.

Application workflows emit operational events through
the Python standard logging interface.

The domain layer remains independent of logging
infrastructure.

## 3. Structured Log Format

Each JSON Lines entry contains:

- UTC timestamp.
- Logging level.
- Logger name.
- Operational event name.
- Execution identifier, when available.
- Validation run identifier, when available.
- Approved operational metadata.

## 4. Execution Traceability

The execution ID identifies the complete operation,
including failures before validation starts.

The run ID identifies the validation result and its
associated financial report.

Both identifiers are recorded when available.

## 5. Operational Events

| Event | Description |
| --- | --- |
| application_started | Application execution started |
| workflow_started | Reporting workflow started |
| validation_started | Financial validation started |
| validation_completed | Financial validation completed |
| report_generation_started | Excel generation started |
| report_generation_completed | Excel generation completed |
| workflow_completed | Reporting workflow completed |
| application_completed | Application execution completed |
| workflow_failed | Workflow execution failed |
| application_failed | Application execution failed |
| application_interrupted | Execution interrupted |

## 6. Logging Configuration

| Setting | Default |
| --- | --- |
| LOG_LEVEL | INFO |
| LOG_DIR | logs |
| LOG_MAX_BYTES | 5242880 |
| LOG_BACKUP_COUNT | 5 |

The application reads operating system environment
variables.

The .env.example file documents available settings
but is not loaded automatically.

## 7. Error Handling

Application exceptions are classified into controlled
error codes and safe user-facing messages.

Raw exception messages are not included in structured
operational logs.

Financial rule violations are expected validation
results and are not treated as application failures.

## 8. Exit Codes

| Code | Meaning |
| --- | --- |
| 0 | Successful execution |
| 1 | Unexpected application error |
| 2 | Invalid command-line arguments |
| 3 | Required file not found |
| 4 | Permission denied |
| 5 | Controlled application error |
| 6 | Report generation error |
| 7 | Initialization or configuration error |
| 8 | Input/output error |
| 130 | User interruption |

## 9. Usage

Generate a report with standard logging:

    python scripts/generate_report.py --input records.csv

Enable DEBUG logging:

    python scripts/generate_report.py --input records.csv --log-level DEBUG

Disable console logging:

    python scripts/generate_report.py --input records.csv --quiet

Specify a custom logging directory:

    python scripts/generate_report.py --input records.csv --log-dir logs/custom

## 10. Data Privacy

The structured formatter accepts an explicit set of
operational metadata fields.

Financial records, vendor names, credentials, private
file paths, and raw exception messages must not be
passed to operational logging events.

Generated logs are excluded from version control.

The metadata allowlist is not a general-purpose
data loss prevention mechanism.

## 11. Testing

Automated tests verify:

- Structured JSON formatting.
- Logging level filtering.
- Handler configuration.
- Automatic log rotation.
- Sensitive field exclusion.
- Error classification.
- Execution identifier consistency.
- Validation run correlation.
- Command-line exit codes.
- Successful and failed execution events.

## 12. Known Limitations

- Logging is currently stored in local files.
- Concurrent processes require a separate logging strategy.
- Logs are not immutable or tamper-evident audit records.
- Centralized cloud monitoring is not implemented.
- Raw exception messages and stack traces are intentionally
  excluded from operational logs.
- Command-line parsing errors occur before logging starts.
- The Excel Audit Log worksheet contains execution metadata
  rather than a complete copy of the JSON Lines event history.
- Logging is integrated into the report generation entry point
  and reporting workflow.

## 13. Future Improvements

- Centralized log aggregation.
- Configurable monitoring alerts.
- Multiprocess-safe logging.
- Operational metrics integration.
- Additional command-line entry point instrumentation.
- Tamper-evident audit storage where required.
