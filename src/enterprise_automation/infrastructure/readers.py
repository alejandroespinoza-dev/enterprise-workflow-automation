"""Financial dataset readers and schema verification."""

import csv
from collections.abc import Sequence
from dataclasses import fields
from pathlib import Path
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from enterprise_automation.application.ports import DatasetReader
from enterprise_automation.domain.exceptions import (
    DataIngestionError,
    InvalidSchemaError,
    UnsupportedFileFormatError,
)
from enterprise_automation.domain.models import FinancialRecord

EXPECTED_FIELDS = tuple(item.name for item in fields(FinancialRecord))


def validate_headers(headers: Sequence[object]) -> None:
    """Verify the dataset contains all expected columns."""
    if len(headers) != len(set(headers)):
        raise InvalidSchemaError("Duplicate column headers detected.")

    missing = set(EXPECTED_FIELDS) - set(headers)

    if missing:
        raise InvalidSchemaError(
            f"Missing required columns: {', '.join(sorted(missing))}"
        )


class CsvDatasetReader:
    """Read comma-separated financial datasets."""

    def read(self, file_path: Path) -> list[dict[str, object]]:
        """Load CSV records without automatic type conversion."""
        try:
            with file_path.open(
                encoding="utf-8-sig",
                newline="",
            ) as file:
                reader = csv.DictReader(file, strict=True)

                if reader.fieldnames is None:
                    raise InvalidSchemaError("CSV file has no headers.")

                validate_headers(reader.fieldnames)

                records = []

                for row in reader:
                    if None in row:
                        raise InvalidSchemaError(
                            "CSV row contains unexpected extra values."
                        )

                    records.append({name: row.get(name) for name in EXPECTED_FIELDS})

                return records

        except (OSError, UnicodeError, csv.Error) as error:
            raise DataIngestionError(f"Unable to read CSV file: {file_path}") from error


class ExcelDatasetReader:
    """Read XLSX financial datasets."""

    def read(self, file_path: Path) -> list[dict[str, object]]:
        """Load financial records from an Excel worksheet."""
        try:
            workbook = load_workbook(
                file_path,
                read_only=True,
                data_only=True,
            )

            try:
                worksheet = (
                    workbook["Financial Records"]
                    if "Financial Records" in workbook.sheetnames
                    else workbook.active
                )

                if worksheet is None:
                    raise InvalidSchemaError("Excel workbook contains no worksheet.")

                rows = iter(worksheet.values)
                headers = next(rows, None)

                if headers is None:
                    raise InvalidSchemaError("Excel worksheet has no headers.")

                validate_headers(headers)

                column_positions = {
                    name: headers.index(name) for name in EXPECTED_FIELDS
                }

                return [
                    {
                        name: (row[position] if position < len(row) else None)
                        for name, position in column_positions.items()
                    }
                    for row in rows
                ]

            finally:
                workbook.close()

        except (
            OSError,
            BadZipFile,
            InvalidFileException,
            ValueError,
        ) as error:
            raise DataIngestionError(
                f"Unable to read Excel file: {file_path}"
            ) from error


def get_dataset_reader(file_path: Path) -> DatasetReader:
    """Select the appropriate reader for the file extension."""
    match file_path.suffix.lower():
        case ".csv":
            return CsvDatasetReader()

        case ".xlsx":
            return ExcelDatasetReader()

        case _:
            raise UnsupportedFileFormatError(
                f"Unsupported file format: {file_path.suffix}"
            )
