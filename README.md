
# Enterprise Workflow Automation

![Status](https://img.shields.io/badge/status-in%20development-orange)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/Python-3.15.3-blue)
![Tests](https://img.shields.io/badge/Tests-286%20Passed-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-97.79%25-brightgreen)
![Quality Gates](https://img.shields.io/badge/Quality%20Gates-4%2F4-brightgreen)
![Business Rules](https://img.shields.io/badge/Business%20Rules-15-blue)
![Code Style](https://img.shields.io/badge/Code%20Style-Ruff-black)

A Python-based enterprise automation solution designed to
streamline financial data processing, business rule validation,
exception detection, and automated reporting.

## Overview

Enterprise Workflow Automation simulates a corporate financial
operations environment where analysts must process and validate
structured financial records before generating operational reports.

The project focuses on reducing repetitive manual verification
activities through configurable business rules, automated data
processing, and structured exception reporting.

## Business Problem

Manual financial data verification can be time-consuming,
repetitive, and susceptible to human error.

Common challenges include:

- Duplicate financial transactions.
- Missing required information.
- Invalid financial amounts.
- Inconsistent approval statuses.
- Unsupported currencies.
- Invalid transaction dates.
- Missing document references.
- Limited operational traceability.

## Proposed Solution

The application will provide a modular automation workflow
capable of importing, normalizing, validating, and classifying
financial records.

The processed results will be exported into structured Excel
reports containing validation summaries, valid records,
invalid records, exceptions, and audit information.

## Planned Features

- Excel and CSV file ingestion.
- Financial data normalization.
- Configurable business validation rules.
- Duplicate transaction detection.
- Multiple validation errors per record.
- Automated exception reporting.
- Excel report generation.
- Processing metrics and audit logs.
- Reproducible synthetic dataset generation.
- Command-line interface.
- Automated software testing.
- Continuous integration.
- Performance benchmarking.

## Planned Technology Stack

| Category | Technology |
| --- | --- |
| Programming Language | Python 3.12 |
| Data Processing | Pandas |
| Excel Reporting | OpenPyXL |
| Synthetic Data | Faker |
| Configuration | YAML / PyYAML |
| Model Validation | Pydantic |
| Command-Line Interface | Argparse |
| Logging | Python Logging |
| Testing | Pytest |
| Code Quality | Ruff |
| Continuous Integration | GitHub Actions |
| Version Control | Git |

## Planned Architecture

The application will follow a modular architecture with
separation of responsibilities across the following layers:

- Presentation Layer
- Application Layer
- Domain Layer
- Infrastructure Layer

### Conceptual Workflow

```mermaid
flowchart TD
    A[Excel or CSV Input] --> B[Data Ingestion]
    B --> C[Data Normalization]
    C --> D[Business Rules Engine]
    D --> E[Valid Records]
    D --> F[Invalid Records]
    E --> G[Report Generation]
    F --> G
    G --> H[Excel Report]
    G --> I[Processing Metrics]
    G --> J[Audit Logs]
```

## Project Objectives

- Automate repetitive financial verification activities.
- Improve data quality and consistency.
- Standardize business validation procedures.
- Provide operational traceability.
- Demonstrate modular software architecture.
- Implement reproducible testing and benchmarking.
- Document the complete software development lifecycle.

## Development Roadmap

### Phase 1 - Project Foundation

- [x] Define business problem and project objectives.
- [x] Define project scope and preliminary requirements.
- [x] Create GitHub repository.
- [x] Configure development environment.
- [x] Establish project structure.
- [x] Generate synthetic datasets.

### Phase 2 - Financial Validation Engine

- [x] Implement CSV and Excel dataset readers.
- [x] Implement financial record normalization.
- [x] Implement YAML configuration management.
- [x] Implement fifteen business validation rules.
- [x] Implement duplicate transaction detection.
- [x] Implement validation workflow orchestration.
- [x] Implement automated validation tests.
- [ ] Generate automated Excel reports.

### Phase 3 - Reporting and Automation

- [ ] Implement exception reporting.
- [ ] Generate Excel reports.
- [ ] Implement processing metrics.
- [ ] Implement audit logging.
- [ ] Develop command-line interface.

### Phase 4 - Quality and DevOps

- [ ] Implement unit tests.
- [ ] Implement integration tests.
- [ ] Measure code coverage.
- [ ] Configure code quality checks.
- [ ] Configure GitHub Actions.
- [ ] Review security and privacy requirements.

### Phase 5 - Performance and Release

- [ ] Execute performance benchmarks.
- [ ] Document measured results.
- [ ] Complete technical documentation.
- [ ] Add application screenshots.
- [ ] Publish version 1.0.0.


## Getting Started

### Prerequisites

- Python 3.12
- Git
- Visual Studio Code (recommended)

### Clone the Repository

```bash
git clone https://github.com/alejandroespinoza-dev/enterprise-workflow-automation.git
cd enterprise-workflow-automation
```

### Create a Virtual Environment

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### Verify the Development Environment

```bash
python -m pip check
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
```

The application is currently under active development.
Business workflow execution commands will be documented
once the core functionality is implemented.


## Synthetic Data Generation

The project includes a reproducible synthetic financial
dataset generator supporting CSV and Excel exports.

### Generate a Dataset

```bash
python scripts/generate_dataset.py --records 1000 --error-rate 0.10 --seed 42 --format both
```

### Supported Capabilities

- Configurable dataset sizes up to 100,000 records.
- Reproducible random seeds.
- Controlled financial anomaly injection.
- Fifteen business rule anomaly scenarios.
- CSV and Excel export.
- JSON anomaly manifests.

Small demonstration datasets are available in
[data/samples](data/samples).

Larger datasets can be generated locally and are excluded
from version control.

For additional information, see the
[Synthetic Data Documentation](docs/synthetic_data.md).

## Financial Validation Engine

The application supports configurable financial validation
using fifteen business rules, structured exception detection,
and dataset-level duplicate analysis.

### Validate a Dataset

```bash
python scripts/validate_dataset.py --input data/samples/financial_records_100_seed_42_errors_0p2.csv
```

### Supported Capabilities

- CSV and Excel ingestion.
- Input schema verification.
- Financial record normalization.
- Configurable YAML business rules.
- Duplicate transaction detection.
- Multiple violations per record.
- Aggregated validation statistics.
- Automated unit and integration testing.

See the [Validation Engine Documentation](docs/validation_engine.md)
for implementation details.


## Automated Excel Reporting

Enterprise Workflow Automation transforms financial
validation results into professional Excel reports
designed for operational analysis and quality assurance.

### Generate a Report

```bash
python scripts/generate_report.py --input data/samples/financial_records_100_seed_42_errors_0p2.csv
```

Generated reports are stored in:

    output/reports/

### Executive Summary

![Executive Summary](docs/screenshots/01-executive-summary.png)

### Exception Reporting

![Exception Reporting](docs/screenshots/04-exception-report.png)

### Business Rule Statistics

![Business Rule Statistics](docs/screenshots/05-rule-statistics.png)

### Report Capabilities

- Executive dashboards and validation KPIs.
- Valid and invalid financial record classification.
- Detailed exception reporting.
- Business rule statistics.
- Execution metadata and traceability.
- Native Excel visualizations.
- Automated workbook generation.

See the [Excel Reporting Documentation](docs/excel_reporting.md)
for implementation details.


## Operational Logging and Error Handling

Enterprise Workflow Automation provides structured
operational logging, execution traceability, and
controlled application error handling.

### Logging Capabilities

- Structured JSON Lines logging.
- Human-readable console messages.
- Unique execution identifiers.
- Validation run correlation.
- Automatic log rotation.
- Configurable logging levels.
- Controlled error messages and exit codes.
- Privacy-conscious operational metadata.

### Generate a Report with Logging

    python scripts/generate_report.py --input records.csv --log-level INFO

Application logs are stored in:

    logs/application.jsonl

### Structured Operational Logging

![Structured Logging](docs/screenshots/07-structured-logging.png)

### Controlled Error Handling

![Error Handling](docs/screenshots/09-error-handling.png)

See the [Logging and Error Handling Documentation](docs/logging_and_error_handling.md)
for implementation details.


## Quality Assurance and Automated Testing

Enterprise Workflow Automation implements a
structured software quality assurance strategy
supported by automated testing, code coverage
analysis, and reproducible quality gates.

### Testing Capabilities

- Unit testing.
- Integration testing.
- End-to-end command-line testing.
- Regression testing.
- Security and privacy testing.
- Boundary value analysis.
- Negative scenario verification.
- Branch coverage analysis.
- Requirements traceability.

### Execute All Quality Checks

    python scripts/quality_check.py

### Execute Automated Tests

    python -m pytest -v

### Generate Code Coverage

    python -m pytest --cov=enterprise_automation --cov-branch --cov-report=html

### Quality Standards

| Quality Metric | Required Standard |
| --- | --- |
| Automated test pass rate | 100% |
| Combined code coverage | At least 85% |
| Linting errors | 0 |
| Formatting violations | 0 |
| Dependency conflicts | 0 |

### Automated Test Results

![Automated Test Results](docs/screenshots/11-automated-test-results.png)

### Code Coverage

![Code Coverage Report](docs/screenshots/12-code-coverage-report.png)

### Quality Gates

![Quality Gates](docs/screenshots/13-quality-gates.png)

### QA Documentation

- [Testing Strategy](docs/qa/test_strategy.md)
- [Test Plan](docs/qa/test_plan.md)
- [Test Case Catalog](docs/qa/test_cases.md)
- [Requirements Traceability Matrix](docs/qa/traceability_matrix.md)
- [Test Execution Report](docs/qa/test_execution_report.md)

## Testing

Automated unit and integration tests will be implemented
throughout the development lifecycle.

Test results and code coverage metrics will be documented
once they are available.

## Performance and Results

Performance benchmarks will be conducted using reproducible
synthetic datasets of different sizes.

No performance improvements or operational savings are
claimed until actual measurements have been completed.

## Security and Data Privacy

This project is an independent portfolio implementation
using synthetic financial data.

It does not contain confidential employer information,
proprietary source code, real customer records, or
production credentials.

See [SECURITY.md](SECURITY.md) for security reporting
guidelines.

## Technical Documentation

- [Project Charter](docs/project_charter.md)
- [System Requirements](docs/requirements.md)
- [System Architecture](docs/architecture/architecture.md)
- [ADR-001: Modular Layered Architecture](docs/architecture/adr/ADR-001-layered-architecture.md)
- [Synthetic Data Documentation](docs/synthetic_data.md)
- [Validation Engine Documentation](docs/validation_engine.md)
- [Excel Reporting Documentation](docs/excel_reporting.md)
- [Logging and Error Handling](docs/logging_and_error_handling.md)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development
standards and contribution guidelines.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for documented changes
and release history.

## License

This project is licensed under the MIT License.

See [LICENSE](LICENSE) for details.

## Author

**Alejandro Espinoza Morales**

Software Developer | Automation & Data Analytics |
Cloud & IT Solutions

- [GitHub](https://github.com/alejandroespinoza-dev)
- [LinkedIn](https://www.linkedin.com/in/alejandro-espinoza-morales-aaa408225/)

---

Developed as an independent professional portfolio project
focused on enterprise automation, software engineering,
data quality, and operational efficiency.
