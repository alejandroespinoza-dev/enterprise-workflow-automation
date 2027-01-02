"""Unit tests for safe application error handling."""

import pytest

from enterprise_automation.domain.exceptions import (
    AutomationError,
    ReportGenerationError,
)
from enterprise_automation.infrastructure.error_handling import (
    ExitCode,
    classify_error,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("error", "expected_code", "expected_exit_code"),
    [
        (
            FileNotFoundError("Missing file"),
            "FILE_NOT_FOUND",
            ExitCode.FILE_NOT_FOUND,
        ),
        (
            PermissionError("Private directory"),
            "PERMISSION_DENIED",
            ExitCode.PERMISSION_DENIED,
        ),
        (
            AutomationError("Application failure"),
            "APPLICATION_ERROR",
            ExitCode.APPLICATION_ERROR,
        ),
        (
            ReportGenerationError("Report failure"),
            "REPORT_GENERATION_ERROR",
            ExitCode.REPORT_ERROR,
        ),
        (
            OSError("Disk failure"),
            "IO_ERROR",
            ExitCode.IO_ERROR,
        ),
        (
            RuntimeError("Unexpected failure"),
            "UNEXPECTED_ERROR",
            ExitCode.UNEXPECTED_ERROR,
        ),
    ],
)
def test_error_classification(
    error,
    expected_code,
    expected_exit_code,
):
    details = classify_error(error)

    assert details.code == expected_code
    assert details.exit_code == expected_exit_code
    assert details.error_type == type(error).__name__


def test_initialization_error():
    details = classify_error(
        ValueError("Invalid configuration"),
        stage="initialization",
    )

    assert details.code == "INITIALIZATION_ERROR"

    assert details.exit_code == ExitCode.CONFIGURATION_ERROR


def test_sensitive_error_message_is_not_exposed():
    error = RuntimeError("password=secret-token")

    details = classify_error(error)

    assert "secret-token" not in details.message
    assert "password" not in details.message


def test_report_error_priority():
    error = ReportGenerationError("Report generation failed")

    details = classify_error(error)

    assert details.exit_code == ExitCode.REPORT_ERROR


def test_exit_codes_are_unique():
    values = [int(code) for code in ExitCode]

    assert len(values) == len(set(values))


def test_success_exit_code():
    assert int(ExitCode.SUCCESS) == 0


def test_interrupted_exit_code():
    assert int(ExitCode.INTERRUPTED) == 130
