"""Unit tests for centralized application logging."""

import json
import logging
from logging.handlers import RotatingFileHandler

import pytest

from enterprise_automation.infrastructure.logging_config import (
    ConsoleLogFormatter,
    JsonLogFormatter,
    close_logging,
    configure_logging,
)

pytestmark = pytest.mark.unit


@pytest.fixture(autouse=True)
def cleanup_logging():
    """Restore logger configuration after every test."""
    logger = logging.getLogger("enterprise_automation")

    original_level = logger.level
    original_propagate = logger.propagate

    yield

    close_logging()

    logger.setLevel(original_level)
    logger.propagate = original_propagate


def create_record(
    message="application_started",
    level=logging.INFO,
):
    return logging.LogRecord(
        name="enterprise_automation.test",
        level=level,
        pathname=__file__,
        lineno=1,
        msg=message,
        args=(),
        exc_info=None,
    )


def test_json_formatter():
    record = create_record()

    payload = json.loads(JsonLogFormatter().format(record))

    assert payload["event"] == "application_started"
    assert payload["level"] == "INFO"
    assert payload["timestamp"].endswith("Z")


def test_execution_context():
    record = create_record()
    record.execution_id = "execution-123"
    record.run_id = "run-456"
    record.total_records = 100

    payload = json.loads(JsonLogFormatter().format(record))

    assert payload["execution_id"] == "execution-123"
    assert payload["run_id"] == "run-456"
    assert payload["total_records"] == 100


def test_sensitive_fields_are_excluded():
    record = create_record()

    record.password = "secret-password"
    record.vendor_name = "Private Vendor"
    record.invoice_amount = 5000
    record.api_key = "secret-token"

    payload = json.loads(JsonLogFormatter().format(record))

    assert "password" not in payload
    assert "vendor_name" not in payload
    assert "invoice_amount" not in payload
    assert "api_key" not in payload


def test_unclassified_message_is_not_exposed():
    record = create_record(message="Private invoice information")

    output = JsonLogFormatter().format(record)

    assert "Private invoice information" not in output
    assert "unclassified_event" in output


def test_exception_message_is_not_exposed():
    try:
        raise ValueError("Sensitive financial details")
    except ValueError:
        import sys

        record = create_record(
            message="application_failed",
            level=logging.ERROR,
        )

        record.exc_info = sys.exc_info()

        output = JsonLogFormatter().format(record)

    assert "Sensitive financial details" not in output
    assert json.loads(output)["error_type"] == "ValueError"


def test_console_formatter():
    record = create_record()
    record.execution_id = "execution-123"

    output = ConsoleLogFormatter().format(record)

    assert "INFO" in output
    assert "application started" in output
    assert "execution-123" in output


def test_log_directory_creation(tmp_path):
    directory = tmp_path / "nested" / "logs"

    configure_logging(
        log_directory=directory,
        console=False,
    )

    assert directory.is_dir()
    assert (directory / "application.jsonl").is_file()


def test_rotating_file_handler(tmp_path):
    logger = configure_logging(
        log_directory=tmp_path,
        console=False,
    )

    assert len(logger.handlers) == 1
    assert isinstance(
        logger.handlers[0],
        RotatingFileHandler,
    )


def test_console_handler_enabled(tmp_path):
    logger = configure_logging(
        log_directory=tmp_path,
        console=True,
    )

    assert len(logger.handlers) == 2


def test_no_duplicate_handlers(tmp_path):
    configure_logging(
        log_directory=tmp_path,
        console=False,
    )

    logger = configure_logging(
        log_directory=tmp_path,
        console=False,
    )

    assert len(logger.handlers) == 1


def test_logger_does_not_propagate(tmp_path):
    logger = configure_logging(
        log_directory=tmp_path,
        console=False,
    )

    assert not logger.propagate


@pytest.mark.parametrize(
    "level",
    ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
)
def test_supported_log_levels(tmp_path, level):
    logger = configure_logging(
        log_directory=tmp_path,
        level=level,
        console=False,
    )

    assert logger.level == getattr(logging, level)


def test_invalid_log_level(tmp_path):
    with pytest.raises(ValueError):
        configure_logging(
            log_directory=tmp_path,
            level="INVALID",
        )


@pytest.mark.parametrize("max_bytes", [0, -1])
def test_invalid_max_bytes(tmp_path, max_bytes):
    with pytest.raises(ValueError):
        configure_logging(
            log_directory=tmp_path,
            max_bytes=max_bytes,
        )


@pytest.mark.parametrize("backup_count", [0, -1])
def test_invalid_backup_count(tmp_path, backup_count):
    with pytest.raises(ValueError):
        configure_logging(
            log_directory=tmp_path,
            backup_count=backup_count,
        )


def test_log_level_filtering(tmp_path):
    logger = configure_logging(
        log_directory=tmp_path,
        level="WARNING",
        console=False,
    )

    logger.info("application_started")
    logger.error("application_failed")

    close_logging()

    content = (tmp_path / "application.jsonl").read_text(encoding="utf-8")

    assert "application_started" not in content
    assert "application_failed" in content


def test_json_lines_file(tmp_path):
    logger = configure_logging(
        log_directory=tmp_path,
        console=False,
    )

    logger.info("application_started")
    logger.info("application_completed")

    close_logging()

    lines = (tmp_path / "application.jsonl").read_text(encoding="utf-8").splitlines()

    events = [json.loads(line) for line in lines]

    assert len(events) == 2
    assert events[0]["event"] == "application_started"
    assert events[1]["event"] == "application_completed"


def test_log_rotation(tmp_path):
    logger = configure_logging(
        log_directory=tmp_path,
        max_bytes=512,
        backup_count=2,
        console=False,
    )

    for _ in range(30):
        logger.info(
            "application_started",
            extra={
                "execution_id": "rotation-test",
            },
        )

    close_logging()

    assert (tmp_path / "application.jsonl").exists()
    assert (tmp_path / "application.jsonl.1").exists()
    assert (tmp_path / "application.jsonl.2").exists()

    assert not (tmp_path / "application.jsonl.3").exists()


def test_close_logging(tmp_path):
    logger = configure_logging(
        log_directory=tmp_path,
        console=False,
    )

    close_logging()

    assert logger.handlers == []
