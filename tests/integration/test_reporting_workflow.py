"""End-to-end tests for financial Excel reporting."""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from enterprise_automation.application.reporting_workflow import (
    ReportingWorkflow,
)
from enterprise_automation.application.workflow import (
    ValidationWorkflow,
)
from enterprise_automation.domain.validation import (
    FinancialValidationEngine,
)
from enterprise_automation.infrastructure.configuration import (
    load_settings,
)
from enterprise_automation.infrastructure.dataset_exporter import (
    DatasetExporter,
)
from enterprise_automation.infrastructure.normalization import (
    FinancialRecordNormalizer,
)
from enterprise_automation.infrastructure.readers import (
    get_dataset_reader,
)
from enterprise_automation.infrastructure.reporting import (
    SHEET_NAMES,
    ExcelReportGenerator,
)
from enterprise_automation.infrastructure.synthetic_data import (
    GenerationConfig,
    SyntheticDataGenerator,
)

pytestmark = pytest.mark.integration

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "validation_rules.yaml"


def create_workflow(input_path):
    settings = load_settings(CONFIG_PATH)

    validation = ValidationWorkflow(
        reader=get_dataset_reader(input_path),
        normalizer=FinancialRecordNormalizer(),
        engine=FinancialValidationEngine(settings),
    )

    return ReportingWorkflow(
        validation_workflow=validation,
        report_generator=ExcelReportGenerator(),
    )


@pytest.fixture
def dataset():
    return SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0.20,
            seed=42,
        )
    ).generate()


@pytest.mark.parametrize("file_format", ["csv", "xlsx"])
def test_complete_reporting_workflow(
    tmp_path,
    dataset,
    file_format,
):
    input_path = tmp_path / f"records.{file_format}"

    if file_format == "csv":
        DatasetExporter.export_csv(
            dataset,
            input_path,
        )
    else:
        DatasetExporter.export_excel(
            dataset,
            input_path,
        )

    workflow = create_workflow(input_path)

    execution = workflow.execute(
        input_path,
        tmp_path / "reports",
    )

    result = execution.validation_result

    assert execution.report_path.exists()
    assert result.total_records == 100

    workbook = load_workbook(execution.report_path)

    try:
        assert tuple(workbook.sheetnames) == SHEET_NAMES

        assert workbook["Valid Records"].max_row - 1 == result.valid_records

        assert workbook["Invalid Records"].max_row - 1 == result.invalid_records

        assert workbook["Exceptions"].max_row - 1 == result.exception_count

        assert workbook["Summary"]["A6"].value == result.total_records
    finally:
        workbook.close()


def test_unique_report_paths(tmp_path, dataset):
    input_path = tmp_path / "records.csv"

    DatasetExporter.export_csv(
        dataset,
        input_path,
    )

    workflow = create_workflow(input_path)

    first = workflow.execute(
        input_path,
        tmp_path / "reports",
    )

    second = workflow.execute(
        input_path,
        tmp_path / "reports",
    )

    assert first.report_path != second.report_path
    assert first.report_path.exists()
    assert second.report_path.exists()


def test_input_file_remains_unchanged(
    tmp_path,
    dataset,
):
    input_path = tmp_path / "records.csv"

    DatasetExporter.export_csv(
        dataset,
        input_path,
    )

    original_content = input_path.read_bytes()

    create_workflow(input_path).execute(
        input_path,
        tmp_path / "reports",
    )

    assert input_path.read_bytes() == original_content


def test_rule_statistics_reconciliation(
    tmp_path,
    dataset,
):
    input_path = tmp_path / "records.csv"

    DatasetExporter.export_csv(
        dataset,
        input_path,
    )

    execution = create_workflow(input_path).execute(
        input_path,
        tmp_path / "reports",
    )

    workbook = load_workbook(execution.report_path)

    try:
        total_violations = sum(
            row[2]
            for row in workbook["Rule Statistics"].iter_rows(
                min_row=2,
                values_only=True,
            )
        )

        assert total_violations == execution.validation_result.exception_count
    finally:
        workbook.close()
