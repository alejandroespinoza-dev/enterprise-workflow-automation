"""Normalize raw financial records without losing invalid values."""

from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from enterprise_automation.domain.models import FinancialRecord


def normalize_text(value: object) -> str | None:
    """Normalize text and represent empty values as None."""
    if value is None:
        return None

    text = str(value).strip()

    return text or None


def normalize_upper(value: object) -> str | None:
    """Normalize text using uppercase characters."""
    text = normalize_text(value)

    return text.upper() if text else None


def normalize_date(value: object) -> date | str | None:
    """Convert supported dates while preserving invalid values."""
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    text = normalize_text(value)

    if text is None:
        return None

    try:
        return date.fromisoformat(text)
    except ValueError:
        return text


def normalize_amount(value: object) -> Decimal | str | None:
    """Convert financial amounts to finite Decimal values."""
    text = normalize_text(value)

    if text is None:
        return None

    try:
        amount = Decimal(text)

        if not amount.is_finite():
            return text

        return amount

    except InvalidOperation:
        return text


def normalize_status(value: object) -> str | None:
    """Normalize capitalization for status fields."""
    text = normalize_text(value)

    return text.title() if text else None


class FinancialRecordNormalizer:
    """Convert raw financial mappings into domain records."""

    def normalize(
        self,
        raw_record: Mapping[str, object],
    ) -> FinancialRecord:
        """Normalize the complete financial record."""
        return FinancialRecord(
            transaction_id=normalize_upper(raw_record.get("transaction_id")),
            invoice_number=normalize_upper(raw_record.get("invoice_number")),
            vendor_id=normalize_upper(raw_record.get("vendor_id")),
            vendor_name=normalize_text(raw_record.get("vendor_name")),
            department=normalize_text(raw_record.get("department")),
            transaction_date=normalize_date(raw_record.get("transaction_date")),
            due_date=normalize_date(raw_record.get("due_date")),
            currency=normalize_upper(raw_record.get("currency")),
            invoice_amount=normalize_amount(raw_record.get("invoice_amount")),
            approved_amount=normalize_amount(raw_record.get("approved_amount")),
            approval_status=normalize_status(raw_record.get("approval_status")),
            document_reference=normalize_text(raw_record.get("document_reference")),
            payment_status=normalize_status(raw_record.get("payment_status")),
            processed_by=normalize_text(raw_record.get("processed_by")),
        )
