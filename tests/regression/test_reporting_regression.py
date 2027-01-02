"""Regression tests for financial reporting workflows."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

pytestmark = [
    pytest.mark.regression,
    pytest.mark.integration,
]

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SCRIPT_PATH = PROJECT_ROOT / "scripts" / "generate_report.py"

CONFIG_PATH = PROJECT_ROOT / "config" / "validation_rules.yaml"

DATASET_PATH = (
    PROJECT_ROOT / "data" / "synthetic" / "financial_records_100_seed_42_errors_0p1.csv"
)

EXPECTED_SHEETS = [
    "Summary",
    "Valid Records",
    "Invalid Records",
    "Exceptions",
    "Rule Statistics",
    "Audit Log",
]


@pytest.fixture(scope="module")
def reporting_execution(tmp_path_factory):
    """Execute a reproducible reporting workflow."""
    directory = tmp_path_factory.mktemp("reporting-regression")

    assert DATASET_PATH.is_file(), "Generate the required synthetic dataset first."

    process = subprocess.run(
        [
            sys.executable,
            str(SCRIPT_PATH),
            "--input",
            str(DATASET_PATH),
            "--config",
            str(CONFIG_PATH),
            "--output-dir",
            str(directory / "reports"),
            "--log-dir",
            str(directory / "logs"),
            "--log-level",
            "INFO",
            "--quiet",
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )

    return directory, process


def test_reporting_exit_code(reporting_execution):
    """Verify successful report generation."""
    _, process = reporting_execution

    assert process.returncode == 0, process.stderr


def test_single_excel_report(reporting_execution):
    """Verify that one report is generated."""
    directory, _ = reporting_execution

    reports = list((directory / "reports").glob("*.xlsx"))

    assert len(reports) == 1


def test_excel_report_is_readable(reporting_execution):
    """Verify that the workbook is not corrupted."""
    directory, _ = reporting_execution

    report = next((directory / "reports").glob("*.xlsx"))

    workbook = load_workbook(
        report,
        read_only=True,
    )

    try:
        assert workbook.sheetnames
    finally:
        workbook.close()


@pytest.mark.parametrize(
    "sheet_name",
    EXPECTED_SHEETS,
)
def test_required_worksheets(
    reporting_execution,
    sheet_name,
):
    """Verify that every required worksheet exists."""
    directory, _ = reporting_execution

    report = next((directory / "reports").glob("*.xlsx"))

    workbook = load_workbook(
        report,
        read_only=True,
    )

    try:
        assert sheet_name in workbook.sheetnames
    finally:
        workbook.close()


def test_workbook_sheet_count(reporting_execution):
    """Verify the expected workbook structure."""
    directory, _ = reporting_execution

    report = next((directory / "reports").glob("*.xlsx"))

    workbook = load_workbook(
        report,
        read_only=True,
    )

    try:
        assert len(workbook.sheetnames) == 6
    finally:
        workbook.close()


def test_audit_log_exists(reporting_execution):
    """Verify that operational logging remains enabled."""
    directory, _ = reporting_execution

    log_path = directory / "logs" / "application.jsonl"

    assert log_path.is_file()
    assert log_path.stat().st_size > 0


def test_record_count_consistency(reporting_execution):
    """Verify that validation does not lose records."""
    directory, _ = reporting_execution

    log_path = directory / "logs" / "application.jsonl"

    events = [
        json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()
    ]

    validation_event = next(
        event for event in events if event["event"] == "validation_completed"
    )

    assert validation_event["total_records"] == 100

    assert (
        validation_event["valid_records"] + validation_event["invalid_records"]
        == validation_event["total_records"]
    )


def test_report_run_correlation(reporting_execution):
    """Verify report and validation run correlation."""
    directory, _ = reporting_execution

    log_path = directory / "logs" / "application.jsonl"

    events = [
        json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()
    ]

    completed = next(
        event for event in events if event["event"] == "application_completed"
    )

    expected_report = (
        directory / "reports" / f"financial_validation_{completed['run_id']}.xlsx"
    )

    assert expected_report.exists()
