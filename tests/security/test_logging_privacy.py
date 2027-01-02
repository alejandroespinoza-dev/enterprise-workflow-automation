"""Security regression tests for operational logging."""

import json
import logging

import pytest

from enterprise_automation.infrastructure.error_handling import (
    classify_error,
)
from enterprise_automation.infrastructure.logging_config import (
    ConsoleLogFormatter,
    JsonLogFormatter,
)

pytestmark = [
    pytest.mark.security,
    pytest.mark.regression,
]


def create_record(message="application_started"):
    """Create an isolated operational log record."""
    return logging.LogRecord(
        name="enterprise_automation.security",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg=message,
        args=(),
        exc_info=None,
    )


@pytest.mark.parametrize(
    ("field", "sensitive_value"),
    [
        ("password", "private-password"),
        ("api_key", "private-api-key"),
        ("access_token", "private-access-token"),
        ("vendor_name", "private-vendor-name"),
        ("document_reference", "private-document"),
        ("invoice_number", "private-invoice"),
        ("processed_by", "private-employee"),
        ("input_path", "private-file-path"),
        ("financial_record", "private-financial-data"),
        ("connection_string", "private-connection"),
    ],
)
def test_sensitive_metadata_exclusion(
    field,
    sensitive_value,
):
    """Verify exclusion of non-approved metadata."""
    record = create_record()

    setattr(record, field, sensitive_value)

    output = JsonLogFormatter().format(record)
    payload = json.loads(output)

    assert field not in payload
    assert sensitive_value not in output


@pytest.mark.parametrize(
    "formatter",
    [
        JsonLogFormatter(),
        ConsoleLogFormatter(),
    ],
)
def test_unapproved_message_exclusion(formatter):
    """Verify that arbitrary messages are not exposed."""
    record = create_record("Confidential information: private-secret")

    output = formatter.format(record)

    assert "private-secret" not in output


@pytest.mark.parametrize(
    "message",
    [
        "password=private-secret",
        "token=private-secret",
        "vendor=private-secret",
        "path=private-secret",
        "invoice=private-secret",
    ],
)
def test_error_message_sanitization(message):
    """Verify controlled error messages."""
    details = classify_error(RuntimeError(message))

    assert "private-secret" not in details.message


def test_approved_metadata_preserved():
    """Verify safe operational metadata remains available."""
    record = create_record()

    record.execution_id = "execution-test"
    record.total_records = 100
    record.valid_records = 90
    record.invalid_records = 10

    payload = json.loads(JsonLogFormatter().format(record))

    assert payload["execution_id"] == "execution-test"
    assert payload["total_records"] == 100
    assert payload["valid_records"] == 90
    assert payload["invalid_records"] == 10
