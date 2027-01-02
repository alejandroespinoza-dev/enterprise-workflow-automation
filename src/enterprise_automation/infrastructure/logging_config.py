"""Centralized structured logging configuration."""

import json
import logging
import sys
from datetime import UTC, datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER_NAME = "enterprise_automation"

DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_MAX_BYTES = 5 * 1024 * 1024
DEFAULT_BACKUP_COUNT = 5

ALLOWED_LOG_LEVELS = {
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
}

ALLOWED_EVENTS = frozenset(
    {
        "application_started",
        "application_completed",
        "application_failed",
        "application_interrupted",
        "workflow_started",
        "workflow_completed",
        "workflow_failed",
        "validation_started",
        "validation_completed",
        "report_generation_started",
        "report_generation_completed",
    }
)

ALLOWED_FIELDS = frozenset(
    {
        "execution_id",
        "run_id",
        "input_format",
        "output_format",
        "total_records",
        "valid_records",
        "invalid_records",
        "exception_count",
        "elapsed_seconds",
        "report_size_bytes",
        "error_type",
        "error_code",
        "stage",
        "exit_code",
        "status",
    }
)


def get_safe_event(record: logging.LogRecord) -> str:
    """Return a recognized operational event name."""
    if isinstance(record.msg, str) and record.msg in ALLOWED_EVENTS and not record.args:
        return record.msg

    return "unclassified_event"


class JsonLogFormatter(logging.Formatter):
    """Serialize operational events as JSON Lines."""

    def format(self, record: logging.LogRecord) -> str:
        """Convert a log record into structured JSON."""
        timestamp = datetime.fromtimestamp(
            record.created,
            tz=UTC,
        ).isoformat(timespec="milliseconds")

        payload = {
            "timestamp": timestamp.replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "event": get_safe_event(record),
        }

        for field in sorted(ALLOWED_FIELDS):
            if hasattr(record, field):
                value = getattr(record, field)

                if value is None or isinstance(
                    value,
                    (str, int, float, bool),
                ):
                    payload[field] = value

        if record.exc_info and record.exc_info[0]:
            payload.setdefault(
                "error_type",
                record.exc_info[0].__name__,
            )

        return json.dumps(
            payload,
            ensure_ascii=False,
            allow_nan=False,
        )


class ConsoleLogFormatter(logging.Formatter):
    """Format safe operational messages for the console."""

    def format(self, record: logging.LogRecord) -> str:
        """Return a concise human-readable event."""
        timestamp = datetime.fromtimestamp(
            record.created,
            tz=UTC,
        ).strftime("%Y-%m-%d %H:%M:%S")

        event = get_safe_event(record)
        message = event.replace("_", " ")

        execution_id = getattr(
            record,
            "execution_id",
            None,
        )

        context = f" [{execution_id}]" if execution_id else ""

        return f"{timestamp} UTC | {record.levelname:<8} | {message}{context}"


def configure_logging(
    log_directory: Path = Path("logs"),
    level: str = DEFAULT_LOG_LEVEL,
    max_bytes: int = DEFAULT_MAX_BYTES,
    backup_count: int = DEFAULT_BACKUP_COUNT,
    *,
    console: bool = True,
) -> logging.Logger:
    """Configure application logging handlers."""
    normalized_level = level.strip().upper()

    if normalized_level not in ALLOWED_LOG_LEVELS:
        raise ValueError("Unsupported logging level.")

    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive.")

    if backup_count < 1:
        raise ValueError("backup_count must be at least one.")

    log_directory = Path(log_directory)

    log_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_handler = RotatingFileHandler(
        filename=log_directory / "application.jsonl",
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )

    file_handler.setFormatter(JsonLogFormatter())
    file_handler.setLevel(normalized_level)

    logger = logging.getLogger(LOGGER_NAME)

    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    logger.setLevel(normalized_level)
    logger.propagate = False

    logger.addHandler(file_handler)

    if console:
        console_handler = logging.StreamHandler(sys.stderr)

        console_handler.setFormatter(ConsoleLogFormatter())

        console_handler.setLevel(normalized_level)

        logger.addHandler(console_handler)

    return logger


def close_logging() -> None:
    """Flush and close application logging handlers."""
    logger = logging.getLogger(LOGGER_NAME)

    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

        try:
            handler.flush()
        finally:
            handler.close()
