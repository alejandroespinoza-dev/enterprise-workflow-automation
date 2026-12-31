"""Unit tests for financial record normalization."""

from datetime import date, datetime
from decimal import Decimal

import pytest

from enterprise_automation.infrastructure.normalization import (
    FinancialRecordNormalizer,
    normalize_amount,
    normalize_date,
    normalize_status,
    normalize_text,
    normalize_upper,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, None),
        ("", None),
        ("   ", None),
        (" Finance ", "Finance"),
        (123, "123"),
    ],
)
def test_normalize_text(value, expected):
    assert normalize_text(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (" usd ", "USD"),
        ("txn-000001", "TXN-000001"),
        (None, None),
    ],
)
def test_normalize_upper(value, expected):
    assert normalize_upper(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("1500.00", Decimal("1500.00")),
        (1500, Decimal("1500")),
        ("-100.00", Decimal("-100.00")),
        ("NOT_NUMERIC", "NOT_NUMERIC"),
        ("NaN", "NaN"),
        ("Infinity", "Infinity"),
        (None, None),
        ("", None),
    ],
)
def test_normalize_amount(value, expected):
    assert normalize_amount(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2026-05-15", date(2026, 5, 15)),
        ("2026-02-30", "2026-02-30"),
        (datetime(2026, 5, 15, 12), date(2026, 5, 15)),
        (date(2026, 5, 15), date(2026, 5, 15)),
        (None, None),
    ],
)
def test_normalize_date(value, expected):
    assert normalize_date(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (" approved ", "Approved"),
        ("PAID", "Paid"),
        ("pending", "Pending"),
        (None, None),
    ],
)
def test_normalize_status(value, expected):
    assert normalize_status(value) == expected


def test_complete_record_normalization():
    raw = {
        "transaction_id": " txn-000001 ",
        "invoice_number": "inv-000001",
        "invoice_amount": "1500.00",
        "currency": "usd",
        "transaction_date": "2026-05-15",
        "approval_status": "APPROVED",
    }

    record = FinancialRecordNormalizer().normalize(raw)

    assert record.transaction_id == "TXN-000001"
    assert record.invoice_number == "INV-000001"
    assert record.invoice_amount == Decimal("1500.00")
    assert record.currency == "USD"
    assert record.transaction_date == date(2026, 5, 15)
    assert record.approval_status == "Approved"
    assert record.vendor_name is None
