"""Reusable corporate styles for financial Excel reports."""

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

NAVY = "17365D"
BLUE = "4472C4"
LIGHT_BLUE = "DCE6F1"
WHITE = "FFFFFF"
GREEN = "166534"
LIGHT_GREEN = "DCFCE7"
RED = "991B1B"
LIGHT_RED = "FEE2E2"
AMBER = "92400E"
LIGHT_AMBER = "FEF3C7"
GRAY = "64748B"
LIGHT_GRAY = "F1F5F9"
BORDER_COLOR = "D9E2EC"

NUMBER_FORMAT = "#,##0"
MONEY_FORMAT = "#,##0.00;[Red](#,##0.00)"
DATE_FORMAT = "yyyy-mm-dd"
PERCENT_FORMAT = "0.00%"
DURATION_FORMAT = "0.0000"

HEADER_FONT = Font(
    name="Calibri",
    bold=True,
    color=WHITE,
    size=11,
)

HEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor=NAVY,
)

ALTERNATE_FILL = PatternFill(
    fill_type="solid",
    fgColor=LIGHT_GRAY,
)

BOTTOM_BORDER = Border(
    bottom=Side(
        style="thin",
        color=BORDER_COLOR,
    )
)

SEVERITY_COLORS = {
    "critical": (RED, LIGHT_RED),
    "high": (RED, LIGHT_RED),
    "medium": (AMBER, LIGHT_AMBER),
    "low": (GREEN, LIGHT_GREEN),
}


def apply_header(
    worksheet: Worksheet,
    row_number: int = 1,
) -> None:
    """Apply corporate formatting to a worksheet header."""
    for cell in worksheet[row_number]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

    worksheet.row_dimensions[row_number].height = 30


def configure_table(
    worksheet: Worksheet,
    widths: list[int],
) -> None:
    """Configure filters, frozen headers, and column widths."""
    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    for index, width in enumerate(widths, start=1):
        letter = get_column_letter(index)
        worksheet.column_dimensions[letter].width = width

    apply_header(worksheet)


def apply_severity_style(cell, severity: str) -> None:
    """Highlight a cell according to violation severity."""
    foreground, background = SEVERITY_COLORS.get(
        severity.lower(),
        (GRAY, LIGHT_GRAY),
    )

    cell.font = Font(
        name="Calibri",
        bold=True,
        color=foreground,
    )

    cell.fill = PatternFill(
        fill_type="solid",
        fgColor=background,
    )


def apply_kpi_style(
    cell,
    color: str = NAVY,
) -> None:
    """Format an executive summary metric."""
    cell.font = Font(
        name="Calibri",
        bold=True,
        size=18,
        color=color,
    )

    cell.alignment = Alignment(
        horizontal="center",
        vertical="center",
    )

    cell.fill = PatternFill(
        fill_type="solid",
        fgColor=LIGHT_BLUE,
    )
