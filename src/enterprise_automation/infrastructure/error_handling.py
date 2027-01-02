"""Safe application error classification."""

from dataclasses import dataclass
from enum import IntEnum

from enterprise_automation.domain.exceptions import (
    AutomationError,
    ReportGenerationError,
)


class ExitCode(IntEnum):
    """Application process exit codes."""

    SUCCESS = 0
    UNEXPECTED_ERROR = 1
    INVALID_ARGUMENTS = 2
    FILE_NOT_FOUND = 3
    PERMISSION_DENIED = 4
    APPLICATION_ERROR = 5
    REPORT_ERROR = 6
    CONFIGURATION_ERROR = 7
    IO_ERROR = 8
    INTERRUPTED = 130


@dataclass(frozen=True, slots=True)
class ErrorDetails:
    """Safe error information for operational reporting."""

    code: str
    message: str
    exit_code: ExitCode
    error_type: str


def classify_error(
    error: Exception,
    *,
    stage: str = "",
) -> ErrorDetails:
    """Classify an exception without exposing its contents."""
    error_type = type(error).__name__

    if stage == "initialization":
        return ErrorDetails(
            code="INITIALIZATION_ERROR",
            message=(
                "Unable to initialize the application. "
                "Check the configuration and log directory."
            ),
            exit_code=ExitCode.CONFIGURATION_ERROR,
            error_type=error_type,
        )

    if isinstance(error, ReportGenerationError):
        return ErrorDetails(
            code="REPORT_GENERATION_ERROR",
            message=(
                "Unable to generate the Excel report. "
                "Check the output directory and available storage."
            ),
            exit_code=ExitCode.REPORT_ERROR,
            error_type=error_type,
        )

    if isinstance(error, FileNotFoundError):
        return ErrorDetails(
            code="FILE_NOT_FOUND",
            message="A required file or directory was not found.",
            exit_code=ExitCode.FILE_NOT_FOUND,
            error_type=error_type,
        )

    if isinstance(error, PermissionError):
        return ErrorDetails(
            code="PERMISSION_DENIED",
            message=("Insufficient permissions to access a required resource."),
            exit_code=ExitCode.PERMISSION_DENIED,
            error_type=error_type,
        )

    if isinstance(error, AutomationError):
        return ErrorDetails(
            code="APPLICATION_ERROR",
            message=("The application could not complete the requested operation."),
            exit_code=ExitCode.APPLICATION_ERROR,
            error_type=error_type,
        )

    if isinstance(error, OSError):
        return ErrorDetails(
            code="IO_ERROR",
            message="A filesystem or input/output error occurred.",
            exit_code=ExitCode.IO_ERROR,
            error_type=error_type,
        )

    return ErrorDetails(
        code="UNEXPECTED_ERROR",
        message="An unexpected application error occurred.",
        exit_code=ExitCode.UNEXPECTED_ERROR,
        error_type=error_type,
    )
