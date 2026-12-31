"""Tests for financial dataset readers."""

import csv

import pytest

from enterprise_automation.domain.exceptions import (
    DataIngestionError,
    InvalidSchemaError,
    UnsupportedFileFormatError,
)
from enterprise_automation.infrastructure.dataset_exporter import (
    DatasetExporter,
)
from enterprise_automation.infrastructure.readers import (
    EXPECTED_FIELDS,
    CsvDatasetReader,
    ExcelDatasetReader,
    get_dataset_reader,
    validate_headers,
)
from enterprise_automation.infrastructure.synthetic_data import (
    GenerationConfig,
    SyntheticDataGenerator,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def dataset():
    return SyntheticDataGenerator(
        GenerationConfig(
            record_count=20,
            error_rate=0.20,
            seed=42,
        )
    ).generate()


def test_select_csv_reader(tmp_path):
    reader = get_dataset_reader(tmp_path / "records.csv")

    assert isinstance(reader, CsvDatasetReader)


def test_select_excel_reader(tmp_path):
    reader = get_dataset_reader(tmp_path / "records.xlsx")

    assert isinstance(reader, ExcelDatasetReader)


def test_unsupported_file_format(tmp_path):
    with pytest.raises(UnsupportedFileFormatError):
        get_dataset_reader(tmp_path / "records.pdf")


def test_valid_headers():
    validate_headers(EXPECTED_FIELDS)


def test_missing_headers():
    with pytest.raises(InvalidSchemaError):
        validate_headers(EXPECTED_FIELDS[:-1])


def test_duplicate_headers():
    with pytest.raises(InvalidSchemaError):
        validate_headers((*EXPECTED_FIELDS, EXPECTED_FIELDS[0]))


def test_csv_reader(tmp_path, dataset):
    path = tmp_path / "records.csv"

    DatasetExporter.export_csv(dataset, path)

    records = CsvDatasetReader().read(path)

    assert len(records) == 20
    assert tuple(records[0]) == EXPECTED_FIELDS


def test_excel_reader(tmp_path, dataset):
    path = tmp_path / "records.xlsx"

    DatasetExporter.export_excel(dataset, path)

    records = ExcelDatasetReader().read(path)

    assert records == dataset.records


def test_missing_csv_file(tmp_path):
    with pytest.raises(DataIngestionError):
        CsvDatasetReader().read(tmp_path / "missing.csv")


def test_missing_excel_file(tmp_path):
    with pytest.raises(DataIngestionError):
        ExcelDatasetReader().read(tmp_path / "missing.xlsx")


def test_empty_csv_file(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(InvalidSchemaError):
        CsvDatasetReader().read(path)


def test_csv_missing_columns(tmp_path):
    path = tmp_path / "invalid.csv"

    path.write_text(
        "transaction_id,invoice_number\nTXN-000001,INV-000001\n",
        encoding="utf-8",
    )

    with pytest.raises(InvalidSchemaError):
        CsvDatasetReader().read(path)


def test_csv_extra_row_values(tmp_path):
    path = tmp_path / "invalid.csv"

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(EXPECTED_FIELDS)
        writer.writerow(["value"] * (len(EXPECTED_FIELDS) + 1))

    with pytest.raises(InvalidSchemaError):
        CsvDatasetReader().read(path)
