"""Integration tests for the complete validation workflow."""

from pathlib import Path

import pytest

from enterprise_automation.application.workflow import ValidationWorkflow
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
from enterprise_automation.infrastructure.synthetic_data import (
    GenerationConfig,
    SyntheticDataGenerator,
)

pytestmark = pytest.mark.integration

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "validation_rules.yaml"


def execute_workflow(path):
    settings = load_settings(CONFIG_PATH)

    workflow = ValidationWorkflow(
        reader=get_dataset_reader(path),
        normalizer=FinancialRecordNormalizer(),
        engine=FinancialValidationEngine(settings),
    )

    return workflow.execute(path)


@pytest.mark.parametrize("file_format", ["csv", "xlsx"])
def test_clean_dataset_validation(tmp_path, file_format):
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=1000,
            error_rate=0,
            seed=42,
        )
    ).generate()

    path = tmp_path / f"clean.{file_format}"

    if file_format == "csv":
        DatasetExporter.export_csv(dataset, path)
    else:
        DatasetExporter.export_excel(dataset, path)

    result = execute_workflow(path)

    assert result.total_records == 1000
    assert result.valid_records == 1000
    assert result.invalid_records == 0
    assert result.exception_count == 0


@pytest.mark.parametrize("file_format", ["csv", "xlsx"])
def test_detect_all_injected_anomalies(tmp_path, file_format):
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=1000,
            error_rate=0.20,
            seed=42,
        )
    ).generate()

    path = tmp_path / f"anomalies.{file_format}"

    if file_format == "csv":
        DatasetExporter.export_csv(dataset, path)
    else:
        DatasetExporter.export_excel(dataset, path)

    result = execute_workflow(path)

    detected = {
        (item.source_row, issue.rule_id)
        for item in result.results
        for issue in item.issues
    }

    expected = {(anomaly.source_row, anomaly.rule_id) for anomaly in dataset.anomalies}

    expected.update(
        (anomaly.related_source_row, "BR-002")
        for anomaly in dataset.anomalies
        if anomaly.related_source_row is not None
    )

    missing = expected - detected

    assert not missing, f"Undetected anomalies: {missing}"
    assert result.total_records == 1000


def test_csv_and_excel_validation_equivalence(tmp_path):
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=1000,
            error_rate=0.20,
            seed=42,
        )
    ).generate()

    csv_path = tmp_path / "records.csv"
    excel_path = tmp_path / "records.xlsx"

    DatasetExporter.export_csv(dataset, csv_path)
    DatasetExporter.export_excel(dataset, excel_path)

    csv_result = execute_workflow(csv_path)
    excel_result = execute_workflow(excel_path)

    assert csv_result.results == excel_result.results
    assert csv_result.valid_records == excel_result.valid_records
    assert csv_result.invalid_records == excel_result.invalid_records
    assert csv_result.exception_count == excel_result.exception_count


def test_source_dataset_remains_unchanged(tmp_path):
    dataset = SyntheticDataGenerator(GenerationConfig(record_count=100)).generate()

    path = tmp_path / "records.csv"

    DatasetExporter.export_csv(dataset, path)

    original_content = path.read_bytes()

    execute_workflow(path)

    assert path.read_bytes() == original_content
