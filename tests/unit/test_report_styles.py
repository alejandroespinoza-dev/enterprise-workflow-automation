"""Unit tests for reusable Excel report styles."""

import pytest
from openpyxl import Workbook

from enterprise_automation.infrastructure.report_styles import (
    NAVY,
    SEVERITY_COLORS,
    apply_header,
    apply_kpi_style,
    apply_severity_style,
    configure_table,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def worksheet():
    workbook = Workbook()

    yield workbook.active

    workbook.close()


def test_header_style(worksheet):
    worksheet.append(["Rule ID", "Description"])

    apply_header(worksheet)

    assert worksheet["A1"].font.bold
    assert worksheet["A1"].fill.fgColor.rgb.endswith(NAVY)


def test_table_configuration(worksheet):
    worksheet.append(["ID", "Description"])
    worksheet.append(["BR-001", "Required fields"])

    configure_table(worksheet, [15, 40])

    assert worksheet.freeze_panes == "A2"
    assert worksheet.auto_filter.ref == "A1:B2"
    assert worksheet.column_dimensions["A"].width == 15
    assert not worksheet.sheet_view.showGridLines


@pytest.mark.parametrize(
    "severity",
    ["Critical", "High", "Medium", "Low"],
)
def test_severity_style(worksheet, severity):
    cell = worksheet["A1"]

    apply_severity_style(cell, severity)

    foreground, background = SEVERITY_COLORS[severity.lower()]

    assert cell.font.color.rgb.endswith(foreground)
    assert cell.fill.fgColor.rgb.endswith(background)


def test_unknown_severity_style(worksheet):
    cell = worksheet["A1"]

    apply_severity_style(cell, "Unknown")

    assert cell.font.bold
    assert cell.fill.fill_type == "solid"


def test_kpi_style(worksheet):
    cell = worksheet["A1"]
    cell.value = 1000

    apply_kpi_style(cell)

    assert cell.font.bold
    assert cell.font.sz == 18
    assert cell.value == 1000
