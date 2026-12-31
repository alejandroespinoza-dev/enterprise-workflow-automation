"""Unit tests for financial domain models and exceptions."""

from dataclasses import FrozenInstanceError, replace
from datetime import date
from decimal import Decimal
from uuid import UUID

import pytest

from enterprise_automation.domain.enums import (
    ApprovalStatus,
    Currency,
    PaymentStatus,
    Severity,
    ValidationStatus,
)
from enterprise_automation.domain.exceptions import (
    AutomationError,
    DataIngestionError,
    InvalidSchemaError,
    UnsupportedFileFormatError,
)
from enterprise_automation.domain.models import (
    BatchValidationResult,
    FinancialRecord,
    RecordValidationResult,
    ValidationIssue,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def financial_record() -> FinancialRecord:
    """Provide a valid synthetic financial record."""
    return FinancialRecord(
        transaction_id="TXN-000001",
        invoice_number="INV-000001",
        vendor_id="VND-001",
        vendor_name="Synthetic Vendor",
        department="Finance",
        transaction_date=date(2026, 12, 1),
        due_date=date(2026, 12, 31),
        currency=Currency.USD,
        invoice_amount=Decimal("1500.00"),
        approved_amount=Decimal("1500.00"),
        approval_status=ApprovalStatus.APPROVED,
        document_reference="DOC-000001",
        payment_status=PaymentStatus.PAID,
        processed_by="USR-001",
    )


@pytest.fixture
def validation_issue() -> ValidationIssue:
    """Provide a sample business rule violation."""
    return ValidationIssue(
        rule_id="BR-005",
        field_name="invoice_amount",
        message="Invoice amount must be greater than zero.",
        severity=Severity.HIGH,
        actual_value="-100.00",
        expected_value="Greater than zero",
    )


def test_financial_record_creation(financial_record):
    assert financial_record.transaction_id == "TXN-000001"
    assert financial_record.vendor_name == "Synthetic Vendor"


def test_financial_amount_uses_decimal(financial_record):
    assert isinstance(financial_record.invoice_amount, Decimal)
    assert financial_record.invoice_amount == Decimal("1500.00")


def test_financial_record_is_immutable(financial_record):
    with pytest.raises(FrozenInstanceError):
        financial_record.transaction_id = "TXN-999999"


def test_financial_record_accepts_missing_fields(financial_record):
    record = replace(financial_record, invoice_number=None)

    assert record.invoice_number is None


def test_financial_record_preserves_invalid_amount(financial_record):
    record = replace(financial_record, invoice_amount="invalid")

    assert record.invoice_amount == "invalid"


def test_validation_issue_creation(validation_issue):
    assert validation_issue.rule_id == "BR-005"
    assert validation_issue.severity == Severity.HIGH


def test_valid_record_result(financial_record):
    result = RecordValidationResult(
        record=financial_record,
        source_row=2,
    )

    assert result.is_valid is True
    assert result.status == ValidationStatus.VALID


def test_invalid_record_result(financial_record, validation_issue):
    result = RecordValidationResult(
        record=financial_record,
        source_row=2,
        issues=(validation_issue,),
    )

    assert result.is_valid is False
    assert result.status == ValidationStatus.INVALID


def test_record_exception_count(financial_record, validation_issue):
    result = RecordValidationResult(
        record=financial_record,
        source_row=2,
        issues=(validation_issue, validation_issue),
    )

    assert result.exception_count == 2


def test_source_row_is_preserved(financial_record):
    result = RecordValidationResult(
        record=financial_record,
        source_row=25,
    )

    assert result.source_row == 25


def test_empty_batch_result():
    batch = BatchValidationResult()

    assert batch.total_records == 0
    assert batch.valid_records == 0
    assert batch.invalid_records == 0
    assert batch.exception_count == 0
    assert batch.validation_rate == 0.0


def test_batch_aggregates_results(
    financial_record,
    validation_issue,
):
    valid_result = RecordValidationResult(
        record=financial_record,
        source_row=2,
    )

    invalid_result = RecordValidationResult(
        record=financial_record,
        source_row=3,
        issues=(validation_issue, validation_issue),
    )

    batch = BatchValidationResult(results=(valid_result, invalid_result))

    assert batch.total_records == 2
    assert batch.valid_records == 1
    assert batch.invalid_records == 1
    assert batch.exception_count == 2
    assert batch.validation_rate == 50.0


def test_batch_filters_valid_results(
    financial_record,
    validation_issue,
):
    valid_result = RecordValidationResult(
        record=financial_record,
        source_row=2,
    )

    invalid_result = RecordValidationResult(
        record=financial_record,
        source_row=3,
        issues=(validation_issue,),
    )

    batch = BatchValidationResult(results=(valid_result, invalid_result))

    assert batch.valid_results == (valid_result,)
    assert batch.invalid_results == (invalid_result,)


def test_batch_generates_unique_run_ids():
    first_batch = BatchValidationResult()
    second_batch = BatchValidationResult()

    assert first_batch.run_id != second_batch.run_id
    assert UUID(first_batch.run_id).version == 4


def test_batch_preserves_elapsed_time():
    batch = BatchValidationResult(elapsed_seconds=1.25)

    assert batch.elapsed_seconds == 1.25


@pytest.mark.parametrize(
    ("enum_value", "expected"),
    [
        (Currency.USD, "USD"),
        (Currency.CRC, "CRC"),
        (Currency.EUR, "EUR"),
        (ApprovalStatus.APPROVED, "Approved"),
        (ApprovalStatus.PENDING, "Pending"),
        (ApprovalStatus.REJECTED, "Rejected"),
        (PaymentStatus.PAID, "Paid"),
        (PaymentStatus.UNPAID, "Unpaid"),
        (Severity.HIGH, "High"),
        (ValidationStatus.VALID, "Valid"),
        (ValidationStatus.INVALID, "Invalid"),
    ],
)
def test_enum_values(enum_value, expected):
    assert enum_value == expected


@pytest.mark.parametrize(
    "exception_class",
    [
        UnsupportedFileFormatError,
        InvalidSchemaError,
    ],
)
def test_exception_hierarchy(exception_class):
    assert issubclass(exception_class, DataIngestionError)
    assert issubclass(exception_class, AutomationError)


def test_custom_exception_message():
    with pytest.raises(
        DataIngestionError,
        match="Unable to read dataset",
    ):
        raise DataIngestionError("Unable to read dataset")
