"""Generate professional Excel financial validation reports."""

import os
import re
from collections import Counter
from dataclasses import fields
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile

from openpyxl import Workbook
from openpyxl.chart import BarChart, DoughnutChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.worksheet import Worksheet

from enterprise_automation.domain.exceptions import (
    ReportGenerationError,
)
from enterprise_automation.domain.models import (
    BatchValidationResult,
    FinancialRecord,
)
from enterprise_automation.infrastructure.report_styles import (
    DATE_FORMAT,
    DURATION_FORMAT,
    GREEN,
    MONEY_FORMAT,
    NAVY,
    NUMBER_FORMAT,
    PERCENT_FORMAT,
    RED,
    WHITE,
    apply_kpi_style,
    apply_severity_style,
    configure_table,
)

SHEET_NAMES = (
    "Summary",
    "Valid Records",
    "Invalid Records",
    "Exceptions",
    "Rule Statistics",
    "Audit Log",
)

FINANCIAL_FIELDS = tuple(field.name for field in fields(FinancialRecord))

ILLEGAL_XML_CHARACTERS = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F]")

RULE_DESCRIPTIONS = {
    "BR-001": "Required financial fields",
    "BR-002": "Duplicate transaction identifiers",
    "BR-003": "Transaction identifier format",
    "BR-004": "Invoice identifier format",
    "BR-005": "Positive invoice amount",
    "BR-006": "Valid approved amount",
    "BR-007": "Supported currency",
    "BR-008": "Valid transaction date",
    "BR-009": "Consistent due date",
    "BR-010": "Supported approval status",
    "BR-011": "Supported payment status",
    "BR-012": "Recognized department",
    "BR-013": "Required approval documentation",
    "BR-014": "Consistent approved amount",
    "BR-015": "Approval required for paid records",
}


def safe_excel_value(value: object) -> object:
    """Convert values to Excel-compatible representations."""
    if value is None:
        return None

    if isinstance(value, Decimal):
        if not value.is_finite():
            return str(value)

        # Excel supports approximately 15 significant digits.
        # Preserve larger values as text to avoid silent rounding.
        if len(value.as_tuple().digits) > 15:
            return str(value)

        if value != 0 and not -307 <= value.adjusted() <= 307:
            return str(value)

        return value

    if isinstance(value, datetime):
        return value.isoformat()

    if isinstance(value, date):
        return value

    if isinstance(value, (int, float, bool)):
        return value

    text = ILLEGAL_XML_CHARACTERS.sub("", str(value))

    return text[:32767]


def append_safe_row(
    worksheet: Worksheet,
    values,
) -> None:
    """Append values while preventing Excel formula injection."""
    worksheet.append([safe_excel_value(value) for value in values])

    for cell in worksheet[worksheet.max_row]:
        if isinstance(cell.value, str):
            cell.data_type = "s"


class ExcelReportGenerator:
    """Generate a six-sheet financial validation workbook."""

    def generate(
        self,
        result: BatchValidationResult,
        output_path: Path,
    ) -> Path:
        """Create and save a financial validation report."""
        output_path = Path(output_path)

        if output_path.suffix.lower() != ".xlsx":
            raise ReportGenerationError("Report output must use the .xlsx extension.")

        if output_path.exists():
            raise ReportGenerationError(f"Report already exists: {output_path}")

        workbook = None
        temporary_path = None

        try:
            output_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            workbook = self.build_workbook(result)

            with NamedTemporaryFile(
                dir=output_path.parent,
                suffix=".xlsx",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)

            workbook.save(temporary_path)

            # Publish without replacing an existing destination.
            # Both paths are on the same filesystem.
            os.link(temporary_path, output_path)

            return output_path

        except Exception as error:
            raise ReportGenerationError(
                f"Unable to generate report: {output_path}"
            ) from error

        finally:
            if workbook is not None:
                workbook.close()

            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def build_workbook(
        self,
        result: BatchValidationResult,
    ) -> Workbook:
        """Build the complete report workbook."""
        workbook = Workbook()

        summary = workbook.active
        summary.title = "Summary"

        for name in SHEET_NAMES[1:]:
            workbook.create_sheet(name)

        workbook.properties.title = "Financial Validation Report"

        workbook.properties.creator = "Enterprise Workflow Automation"

        workbook.properties.description = "Automated financial data validation results."

        self._write_summary(
            workbook["Summary"],
            result,
        )

        self._write_records(
            workbook["Valid Records"],
            result,
            valid=True,
        )

        self._write_records(
            workbook["Invalid Records"],
            result,
            valid=False,
        )

        self._write_exceptions(
            workbook["Exceptions"],
            result,
        )

        self._write_rule_statistics(
            workbook["Rule Statistics"],
            result,
        )

        self._write_audit_log(
            workbook["Audit Log"],
            result,
        )

        self._add_charts(workbook, result)

        return workbook

    def _write_summary(
        self,
        worksheet: Worksheet,
        result: BatchValidationResult,
    ) -> None:
        """Write executive summary and validation KPIs."""
        worksheet.sheet_view.showGridLines = False

        worksheet.merge_cells("A1:F2")
        worksheet["A1"] = "ENTERPRISE WORKFLOW AUTOMATION"

        worksheet["A1"].font = Font(
            name="Calibri",
            bold=True,
            size=20,
            color=WHITE,
        )

        worksheet["A1"].fill = PatternFill(
            fill_type="solid",
            fgColor=NAVY,
        )

        worksheet["A1"].alignment = Alignment(
            vertical="center",
        )

        worksheet.merge_cells("A3:F3")
        worksheet["A3"] = "Financial Validation - Executive Summary"

        worksheet["A3"].font = Font(
            bold=True,
            size=13,
            color=NAVY,
        )

        metrics = (
            (
                "A5:B5",
                "A6:B7",
                "Total Records",
                result.total_records,
                NAVY,
                NUMBER_FORMAT,
            ),
            (
                "C5:D5",
                "C6:D7",
                "Valid Records",
                result.valid_records,
                GREEN,
                NUMBER_FORMAT,
            ),
            (
                "E5:F5",
                "E6:F7",
                "Invalid Records",
                result.invalid_records,
                RED,
                NUMBER_FORMAT,
            ),
            (
                "A9:B9",
                "A10:B11",
                "Total Exceptions",
                result.exception_count,
                RED,
                NUMBER_FORMAT,
            ),
            (
                "C9:D9",
                "C10:D11",
                "Validation Rate",
                (
                    result.valid_records / result.total_records
                    if result.total_records
                    else 0
                ),
                GREEN,
                PERCENT_FORMAT,
            ),
            (
                "E9:F9",
                "E10:F11",
                "Validation Time (s)",
                result.elapsed_seconds,
                NAVY,
                DURATION_FORMAT,
            ),
        )

        for (
            label_range,
            value_range,
            label,
            value,
            color,
            number_format,
        ) in metrics:
            worksheet.merge_cells(label_range)
            worksheet.merge_cells(value_range)

            label_cell = worksheet[label_range.split(":")[0]]

            value_cell = worksheet[value_range.split(":")[0]]

            label_cell.value = label
            label_cell.font = Font(
                bold=True,
                color=NAVY,
            )

            label_cell.alignment = Alignment(
                horizontal="center",
            )

            value_cell.value = value
            value_cell.number_format = number_format

            apply_kpi_style(value_cell, color)

        worksheet["A30"] = "Classification"
        worksheet["B30"] = "Records"
        worksheet["A31"] = "Valid"
        worksheet["B31"] = result.valid_records
        worksheet["A32"] = "Invalid"
        worksheet["B32"] = result.invalid_records

        worksheet["A35"] = "Run ID"
        worksheet.merge_cells("B35:F35")
        worksheet["B35"] = str(result.run_id)
        worksheet["B35"].data_type = "s"

        for column in "ABCDEF":
            worksheet.column_dimensions[column].width = 22

        worksheet.freeze_panes = "A5"

    def _write_records(
        self,
        worksheet: Worksheet,
        result: BatchValidationResult,
        *,
        valid: bool,
    ) -> None:
        """Write valid or invalid financial records."""
        headers = [
            "Source Row",
            *FINANCIAL_FIELDS,
            "Exception Count",
            "Rule IDs",
        ]

        append_safe_row(worksheet, headers)

        for item in result.results:
            if (not item.issues) != valid:
                continue

            rule_ids = ", ".join(sorted({issue.rule_id for issue in item.issues}))

            values = [
                item.source_row,
                *(getattr(item.record, field_name) for field_name in FINANCIAL_FIELDS),
                len(item.issues),
                rule_ids,
            ]

            append_safe_row(worksheet, values)

            row_number = worksheet.max_row

            for index, field_name in enumerate(
                FINANCIAL_FIELDS,
                start=2,
            ):
                cell = worksheet.cell(
                    row=row_number,
                    column=index,
                )

                if field_name in {
                    "invoice_amount",
                    "approved_amount",
                }:
                    cell.number_format = MONEY_FORMAT

                elif field_name in {
                    "transaction_date",
                    "due_date",
                }:
                    cell.number_format = DATE_FORMAT

        widths = [14]

        for field_name in FINANCIAL_FIELDS:
            if field_name == "vendor_name":
                widths.append(36)
            elif field_name == "department":
                widths.append(26)
            else:
                widths.append(max(18, len(field_name) + 3))

        widths.extend([20, 40])

        configure_table(worksheet, widths)

        worksheet.sheet_properties.tabColor = GREEN if valid else RED

    def _write_exceptions(
        self,
        worksheet: Worksheet,
        result: BatchValidationResult,
    ) -> None:
        """Write one row for each detected violation."""
        append_safe_row(
            worksheet,
            [
                "Source Row",
                "Transaction ID",
                "Rule ID",
                "Severity",
                "Field",
                "Message",
                "Actual Value",
                "Expected Value",
            ],
        )

        for item in result.results:
            for issue in item.issues:
                severity = str(issue.severity.value)

                append_safe_row(
                    worksheet,
                    [
                        item.source_row,
                        item.record.transaction_id,
                        issue.rule_id,
                        severity,
                        issue.field_name,
                        issue.message,
                        issue.actual_value,
                        issue.expected_value,
                    ],
                )

                apply_severity_style(
                    worksheet.cell(
                        row=worksheet.max_row,
                        column=4,
                    ),
                    severity,
                )

        configure_table(
            worksheet,
            [14, 22, 15, 15, 24, 65, 32, 45],
        )

        worksheet.sheet_properties.tabColor = RED

    def _write_rule_statistics(
        self,
        worksheet: Worksheet,
        result: BatchValidationResult,
    ) -> None:
        """Aggregate violations by business rule."""
        violation_counts = Counter()
        affected_counts = Counter()

        for item in result.results:
            violation_counts.update(issue.rule_id for issue in item.issues)

            affected_counts.update({issue.rule_id for issue in item.issues})

        append_safe_row(
            worksheet,
            [
                "Rule ID",
                "Description",
                "Violations",
                "Affected Records",
                "Affected Record Rate",
            ],
        )

        rule_ids = sorted(set(RULE_DESCRIPTIONS) | set(violation_counts))

        for rule_id in rule_ids:
            affected = affected_counts[rule_id]

            rate = affected / result.total_records if result.total_records else 0

            append_safe_row(
                worksheet,
                [
                    rule_id,
                    RULE_DESCRIPTIONS.get(
                        rule_id,
                        "Custom business rule",
                    ),
                    violation_counts[rule_id],
                    affected,
                    rate,
                ],
            )

            worksheet.cell(
                row=worksheet.max_row,
                column=5,
            ).number_format = PERCENT_FORMAT

        configure_table(
            worksheet,
            [15, 52, 18, 22, 24],
        )

    def _write_audit_log(
        self,
        worksheet: Worksheet,
        result: BatchValidationResult,
    ) -> None:
        """Write report and execution metadata."""
        append_safe_row(
            worksheet,
            ["Attribute", "Value"],
        )

        metadata = (
            ("Run ID", str(result.run_id)),
            (
                "Report Generated At (UTC)",
                datetime.now(UTC).isoformat(),
            ),
            (
                "Application",
                "Enterprise Workflow Automation",
            ),
            ("Report Format", "XLSX"),
            ("Total Records", result.total_records),
            ("Valid Records", result.valid_records),
            ("Invalid Records", result.invalid_records),
            ("Exceptions", result.exception_count),
            (
                "Validation Time (seconds)",
                result.elapsed_seconds,
            ),
            ("Processing Status", "Completed"),
        )

        for key, value in metadata:
            append_safe_row(
                worksheet,
                [key, value],
            )

        configure_table(worksheet, [36, 65])

    def _add_charts(
        self,
        workbook: Workbook,
        result: BatchValidationResult,
    ) -> None:
        """Add native Excel executive summary charts."""
        summary = workbook["Summary"]
        statistics = workbook["Rule Statistics"]

        if result.total_records:
            classification = DoughnutChart()

            classification.title = "Record Classification"
            classification.holeSize = 60
            classification.width = 13
            classification.height = 8

            classification.add_data(
                Reference(
                    summary,
                    min_col=2,
                    min_row=30,
                    max_row=32,
                ),
                titles_from_data=True,
            )

            classification.set_categories(
                Reference(
                    summary,
                    min_col=1,
                    min_row=31,
                    max_row=32,
                )
            )

            summary.add_chart(
                classification,
                "A13",
            )

        violations = BarChart()

        violations.type = "bar"
        violations.title = "Business Rule Violations"
        violations.x_axis.title = "Violations"
        violations.width = 18
        violations.height = 8
        violations.legend = None
        violations.style = 10

        violations.add_data(
            Reference(
                statistics,
                min_col=3,
                min_row=1,
                max_row=statistics.max_row,
            ),
            titles_from_data=True,
        )

        violations.set_categories(
            Reference(
                statistics,
                min_col=1,
                min_row=2,
                max_row=statistics.max_row,
            )
        )

        summary.add_chart(
            violations,
            "D13",
        )
