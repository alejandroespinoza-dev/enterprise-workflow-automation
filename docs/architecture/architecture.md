
# System Architecture

## 1. Overview

Enterprise Workflow Automation is a modular Python application
designed to automate financial data processing, business rule
validation, exception detection, and operational reporting.

The system follows a layered architecture inspired by Clean
Architecture and SOLID design principles.

## 2. Architectural Objectives

- Maintain separation of concerns.
- Isolate business logic from external technologies.
- Support extensible business validation rules.
- Improve maintainability and testability.
- Preserve financial data precision.
- Support reproducible processing and reporting.
- Enable future integration with additional data sources.

## 3. Architectural Style

The application uses a modular monolithic architecture.

The initial implementation does not require microservices,
distributed processing, external databases, or cloud services.

External dependencies are isolated through application ports.

## 4. Architecture Diagram

```mermaid
flowchart TD
    U[Financial Analyst] --> CLI[Presentation Layer]
    CLI --> APP[Application Layer]
    APP --> DOM[Domain Layer]
    APP --> PORTS[Application Ports]
    CLI --> INFRA[Infrastructure Adapters]
    INFRA -. Implements .-> PORTS
    INFRA --> DOM
    INFRA --> FILES[CSV / Excel / YAML]
```

## 5. Layer Responsibilities

### 5.1 Presentation Layer

Responsible for command-line interaction, argument parsing,
user feedback, and dependency composition.

### 5.2 Application Layer

Responsible for use cases, workflow orchestration,
and external service contracts.

### 5.3 Domain Layer

Contains financial records, business rules, validation issues,
validation results, and domain-related exceptions.

The domain does not depend on Pandas, OpenPyXL, or external
file processing libraries.

### 5.4 Infrastructure Layer

Responsible for file ingestion, normalization, configuration,
Excel reporting, and logging.

Infrastructure adapters implement application-defined ports.

### Synthetic Data Infrastructure

The synthetic data infrastructure consists of two modules:

- `synthetic_data.py`: generates reproducible financial records
  and injects controlled business rule anomalies.
- `dataset_exporter.py`: exports generated records to CSV,
  Excel, and JSON manifest files.

The generation process is independent of the validation engine.

The `scripts/generate_dataset.py` utility provides command-line
access to dataset generation.

## 6. Domain Model

```mermaid
classDiagram
    class FinancialRecord {
        +transaction_id
        +invoice_number
        +vendor_id
        +vendor_name
        +department
        +transaction_date
        +due_date
        +currency
        +invoice_amount
        +approved_amount
        +approval_status
        +document_reference
        +payment_status
        +processed_by
    }

    class ValidationIssue {
        +rule_id
        +field_name
        +message
        +severity
        +actual_value
        +expected_value
    }

    class RecordValidationResult {
        +record
        +source_row
        +issues
        +is_valid
        +status
        +exception_count
    }

    class BatchValidationResult {
        +run_id
        +results
        +elapsed_seconds
        +total_records
        +valid_records
        +invalid_records
        +exception_count
        +validation_rate
    }

    RecordValidationResult --> FinancialRecord
    RecordValidationResult "1" *-- "0..*" ValidationIssue
    BatchValidationResult "1" *-- "0..*" RecordValidationResult
```

## 7. Application Ports

| Port | Responsibility |
| --- | --- |
| DatasetReader | Read structured input datasets |
| RecordNormalizer | Convert raw data into domain records |
| BusinessRule | Evaluate individual business rules |
| ValidationEngine | Validate complete datasets |
| ReportGenerator | Produce validation reports |

Ports are defined using Python Protocols to support structural
subtyping and dependency inversion.

## 8. Planned Processing Workflow

```mermaid
flowchart TD
    A[Input Dataset] --> B[File Ingestion]
    B --> C[Schema Verification]
    C --> D[Data Normalization]
    D --> E[Business Rule Validation]
    E --> F[Dataset-Level Validation]
    F --> G[Aggregate Results]
    G --> H[Valid Records]
    G --> I[Invalid Records]
    G --> J[Validation Exceptions]
    H --> K[Excel Report]
    I --> K
    J --> K
    G --> L[Processing Metrics]
```

## 9. Data Integrity

Financial amounts are represented using Decimal after
successful normalization.

Domain records and validation results use immutable
dataclasses to prevent accidental modification.

Invalid or missing field values may be preserved until
business validation has been completed.

The source dataset must not be modified during processing.

## 10. Error Handling Strategy

The system distinguishes between business validation issues
and application execution failures.

Business validation issues are represented as structured
ValidationIssue objects.

Application failures use a custom exception hierarchy based
on AutomationError.

## 11. Architectural Decisions

| Decision | Rationale |
| --- | --- |
| Modular monolith | Reduce unnecessary operational complexity |
| Layered architecture | Separate business and technical concerns |
| Python 3.15.3 | Current local development environment |
| Dataclasses | Lightweight domain models |
| Decimal | Financial calculation precision |
| Immutable models | Prevent accidental data modification |
| Protocols | Enable dependency inversion |
| YAML configuration | Externalize business rule configuration |
| Pytest | Support automated verification |
| Ruff | Maintain consistent code quality |

## 12. Security and Privacy

The application is developed using synthetic financial data.

Production credentials, real customer records, and confidential
employer information are excluded from the repository.

Generated reports and logs are excluded from version control.

## 13. Implementation Status

The initial architecture includes domain models, enumerations,
custom exceptions, application ports, and automated domain tests.

File ingestion, normalization, business rule execution,
report generation, logging, and CLI orchestration are planned
for subsequent development stages.
