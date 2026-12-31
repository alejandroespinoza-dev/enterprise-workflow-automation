"""Unit tests for financial Excel report generation."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from enterprise_automation.domain.exceptions import (
    ReportGenerationError,
)
from enterprise_automation.domain.models import FinancialRecord
from enterprise_automation.domain.validation import (
    FinancialValidationEngine,
)
from enterprise_automation.infrastructure.configuration import (
    load_settings,
)
from enterprise_automation.infrastructure.reporting import (
    SHEET_NAMES,
    ExcelReportGenerator,
    append_safe_row,
    safe_excel_value,
)

pytestmark = pytest.mark.unit

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "validation_rules.yaml"


@pytest.fixture
def record():
    return FinancialRecord(
        transaction_id="TXN-000001",
        invoice_number="INV-000001",
        vendor_id="VND-001",
        vendor_name="Synthetic Vendor",
        department="Finance",
        transaction_date=date(2026, 5, 15),
        due_date=date(2026, 6, 15),
        currency="USD",
        invoice_amount=Decimal("1500.00"),
        approved_amount=Decimal("1500.00"),
        approval_status="Approved",
        document_reference="DOC-000001",
        payment_status="Paid",
        processed_by="USR-001",
    )


@pytest.fixture
def result(record):
    invalid = replace(
        record,
        transaction_id="TXN-000002",
        currency="XYZ",
        department="Unknown",
    )

    engine = FinancialValidationEngine(load_settings(CONFIG_PATH))

    return engine.validate([record, invalid])


@pytest.fixture
def workbook(result):
    workbook = ExcelReportGenerator().build_workbook(result)

    yield workbook

    workbook.close()


def test_workbook_sheet_names(workbook):
    assert tuple(workbook.sheetnames) == SHEET_NAMES


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("A6", 2),
        ("C6", 1),
        ("E6", 1),
        ("A10", 2),
        ("C10", 0.5),
    ],
)
def test_summary_metrics(workbook, cell, expected):
    assert workbook["Summary"][cell].value == expected


def test_valid_records_sheet(workbook):
    worksheet = workbook["Valid Records"]

    assert worksheet.max_row == 2
    assert worksheet["B2"].value == "TXN-000001"


def test_invalid_records_sheet(workbook):
    worksheet = workbook["Invalid Records"]

    assert worksheet.max_row == 2
    assert worksheet["B2"].value == "TXN-000002"


def test_exception_rows(workbook):
    worksheet = workbook["Exceptions"]

    assert worksheet.max_row == 3

    rules = {
        row[2]
        for row in worksheet.iter_rows(
            min_row=2,
            values_only=True,
        )
    }

    assert rules == {"BR-007", "BR-012"}


def test_rule_statistics(workbook):
    worksheet = workbook["Rule Statistics"]

    statistics = {
        row[0]: row[2]
        for row in worksheet.iter_rows(
            min_row=2,
            values_only=True,
        )
    }

    assert len(statistics) == 15
    assert statistics["BR-007"] == 1
    assert statistics["BR-012"] == 1
    assert statistics["BR-001"] == 0


def test_audit_run_identifier(workbook, result):
    worksheet = workbook["Audit Log"]

    metadata = dict(
        worksheet.iter_rows(
            min_row=2,
            values_only=True,
        )
    )

    assert metadata["Run ID"] == str(result.run_id)
    assert metadata["Total Records"] == 2


def test_summary_charts(workbook):
    assert len(workbook["Summary"]._charts) == 2


@pytest.mark.parametrize(
    "sheet_name",
    SHEET_NAMES[1:],
)
def test_table_filters(workbook, sheet_name):
    worksheet = workbook[sheet_name]

    assert worksheet.freeze_panes == "A2"
    assert worksheet.auto_filter.ref is not None


def test_generate_report(tmp_path, result):
    output = tmp_path / "report.xlsx"

    generated = ExcelReportGenerator().generate(
        result,
        output,
    )

    assert generated == output
    assert output.is_file()
    assert output.stat().st_size > 0

    workbook = load_workbook(output)

    try:
        assert tuple(workbook.sheetnames) == SHEET_NAMES
    finally:
        workbook.close()


def test_create_output_directory(tmp_path, result):
    output = tmp_path / "nested" / "reports" / "report.xlsx"

    ExcelReportGenerator().generate(result, output)

    assert output.exists()


def test_invalid_output_extension(tmp_path, result):
    with pytest.raises(ReportGenerationError):
        ExcelReportGenerator().generate(
            result,
            tmp_path / "report.csv",
        )


def test_existing_report_not_overwritten(tmp_path, result):
    output = tmp_path / "report.xlsx"
    output.write_bytes(b"existing report")

    with pytest.raises(ReportGenerationError):
        ExcelReportGenerator().generate(result, output)

    assert output.read_bytes() == b"existing report"


@pytest.mark.parametrize(
    "value",
    [
        "=SUM(1,2)",
        "+1+1",
        "-1+1",
        "@SUM(1,2)",
    ],
)
def test_formula_injection_prevention(value):
    workbook = Workbook()

    try:
        worksheet = workbook.active

        append_safe_row(worksheet, [value])

        assert worksheet["A1"].value == value
        assert worksheet["A1"].data_type == "s"
    finally:
        workbook.close()


def test_illegal_xml_characters():
    assert safe_excel_value("ABC\x00DEF") == "ABCDEF"


def test_excel_text_length_limit():
    assert len(safe_excel_value("A" * 40000)) == 32767


def test_decimal_precision_preservation():
    value = Decimal("1234567890123456.78")

    assert safe_excel_value(value) == str(value)


def test_nonfinite_decimal():
    assert safe_excel_value(Decimal("NaN")) == "NaN"


def test_empty_batch_reporting():
    engine = FinancialValidationEngine(load_settings(CONFIG_PATH))

    result = engine.validate([])

    workbook = ExcelReportGenerator().build_workbook(result)

    try:
        assert workbook["Summary"]["A6"].value == 0
        assert workbook["Summary"]["C10"].value == 0
        assert workbook["Valid Records"].max_row == 1
        assert workbook["Exceptions"].max_row == 1
    finally:
        workbook.close()
