"""Tests for synthetic dataset file export."""

import csv
import json

import pytest
from openpyxl import load_workbook

from enterprise_automation.infrastructure.dataset_exporter import (
    DatasetExporter,
)
from enterprise_automation.infrastructure.synthetic_data import (
    FIELD_NAMES,
    GenerationConfig,
    SyntheticDataGenerator,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def synthetic_dataset():
    return SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0.20,
            seed=42,
        )
    ).generate()


def test_csv_file_is_created(tmp_path, synthetic_dataset):
    path = tmp_path / "financial_records.csv"

    result = DatasetExporter.export_csv(
        synthetic_dataset,
        path,
    )

    assert result == path
    assert path.exists()


def test_csv_contains_expected_headers(tmp_path, synthetic_dataset):
    path = tmp_path / "financial_records.csv"

    DatasetExporter.export_csv(
        synthetic_dataset,
        path,
    )

    with path.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.DictReader(file)

        assert tuple(reader.fieldnames) == FIELD_NAMES


def test_csv_contains_expected_record_count(
    tmp_path,
    synthetic_dataset,
):
    path = tmp_path / "financial_records.csv"

    DatasetExporter.export_csv(
        synthetic_dataset,
        path,
    )

    with path.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:
        records = list(csv.DictReader(file))

    assert len(records) == 100


def test_excel_file_is_created(tmp_path, synthetic_dataset):
    path = tmp_path / "financial_records.xlsx"

    result = DatasetExporter.export_excel(
        synthetic_dataset,
        path,
    )

    assert result == path
    assert path.exists()


def test_excel_contains_expected_data(
    tmp_path,
    synthetic_dataset,
):
    path = tmp_path / "financial_records.xlsx"

    DatasetExporter.export_excel(
        synthetic_dataset,
        path,
    )

    workbook = load_workbook(
        path,
        read_only=True,
        data_only=True,
    )

    try:
        worksheet = workbook["Financial Records"]

        rows = list(worksheet.values)

        assert rows[0] == FIELD_NAMES
        assert len(rows) == 101

        for row, record in zip(
            rows[1:],
            synthetic_dataset.records,
            strict=True,
        ):
            assert row == tuple(record[field] for field in FIELD_NAMES)
    finally:
        workbook.close()


def test_manifest_contains_generation_metadata(
    tmp_path,
    synthetic_dataset,
):
    path = tmp_path / "manifest.json"

    DatasetExporter.export_manifest(
        synthetic_dataset,
        path,
    )

    with path.open(encoding="utf-8") as file:
        manifest = json.load(file)

    assert manifest["dataset_type"] == "synthetic"
    assert manifest["total_records"] == 100
    assert manifest["injected_record_count"] == 20
    assert manifest["injected_anomaly_count"] == 20
    assert manifest["configuration"]["seed"] == 42
    assert len(manifest["anomalies"]) == 20


def test_export_creates_destination_directory(
    tmp_path,
    synthetic_dataset,
):
    path = tmp_path / "nested" / "directory" / "financial_records.csv"

    DatasetExporter.export_csv(
        synthetic_dataset,
        path,
    )

    assert path.exists()


def test_csv_export_is_reproducible(
    tmp_path,
    synthetic_dataset,
):
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"

    DatasetExporter.export_csv(synthetic_dataset, first)
    DatasetExporter.export_csv(synthetic_dataset, second)

    assert first.read_bytes() == second.read_bytes()


def test_csv_and_excel_contain_equivalent_records(
    tmp_path,
    synthetic_dataset,
):
    csv_path = tmp_path / "records.csv"
    excel_path = tmp_path / "records.xlsx"

    DatasetExporter.export_csv(
        synthetic_dataset,
        csv_path,
    )

    DatasetExporter.export_excel(
        synthetic_dataset,
        excel_path,
    )

    with csv_path.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:
        csv_records = list(csv.reader(file))

    workbook = load_workbook(
        excel_path,
        read_only=True,
        data_only=True,
    )

    try:
        worksheet = workbook["Financial Records"]

        excel_records = [
            ["" if value is None else str(value) for value in row]
            for row in worksheet.values
        ]

        assert csv_records == excel_records
    finally:
        workbook.close()
