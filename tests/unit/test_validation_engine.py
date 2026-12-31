"""Unit tests for configurable financial business validation."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from enterprise_automation.domain.enums import Severity
from enterprise_automation.domain.models import FinancialRecord
from enterprise_automation.domain.validation import (
    FinancialValidationEngine,
)
from enterprise_automation.infrastructure.configuration import (
    load_settings,
)

pytestmark = pytest.mark.unit

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "validation_rules.yaml"


@pytest.fixture
def settings():
    return load_settings(CONFIG_PATH)


@pytest.fixture
def engine(settings):
    return FinancialValidationEngine(settings)


@pytest.fixture
def record():
    return FinancialRecord(
        transaction_id="TXN-000001",
        invoice_number="INV-000001",
        vendor_id="VND-001",
        vendor_name="Synthetic Vendor",
        department="Finance",
        transaction_date=date(2026, 5, 15),
        due_date=date(2026, 6, 15),
        currency="USD",
        invoice_amount=Decimal("1500.00"),
        approved_amount=Decimal("1500.00"),
        approval_status="Approved",
        document_reference="DOC-000001",
        payment_status="Paid",
        processed_by="USR-001",
    )


def test_valid_record(engine, record):
    result = engine.validate([record])

    assert result.valid_records == 1
    assert result.invalid_records == 0
    assert result.exception_count == 0


@pytest.mark.parametrize(
    ("rule_id", "changes"),
    [
        ("BR-001", {"invoice_number": None}),
        ("BR-003", {"transaction_id": "INVALID"}),
        ("BR-004", {"invoice_number": "INVALID"}),
        ("BR-005", {"invoice_amount": Decimal("-100")}),
        ("BR-006", {"approved_amount": "NOT_NUMERIC"}),
        ("BR-007", {"currency": "XYZ"}),
        ("BR-008", {"transaction_date": "2026-02-30"}),
        ("BR-009", {"due_date": date(2026, 1, 1)}),
        ("BR-010", {"approval_status": "Unknown"}),
        ("BR-011", {"payment_status": "Unknown"}),
        ("BR-012", {"department": "Unknown Department"}),
        ("BR-013", {"document_reference": None}),
        ("BR-014", {"approved_amount": Decimal("1600")}),
        ("BR-015", {"approval_status": "Pending"}),
    ],
)
def test_individual_business_rule(
    engine,
    record,
    rule_id,
    changes,
):
    invalid_record = replace(record, **changes)

    result = engine.validate([invalid_record])

    detected_rules = {issue.rule_id for issue in result.results[0].issues}

    assert rule_id in detected_rules
    assert result.invalid_records == 1


def test_duplicate_transactions(engine, record):
    duplicate = replace(
        record,
        invoice_number="INV-000002",
    )

    result = engine.validate([record, duplicate])

    assert result.invalid_records == 2

    for item in result.results:
        assert any(issue.rule_id == "BR-002" for issue in item.issues)


def test_missing_identifiers_are_not_duplicates(engine, record):
    missing_id = replace(record, transaction_id=None)

    result = engine.validate([missing_id, missing_id])

    for item in result.results:
        assert not any(issue.rule_id == "BR-002" for issue in item.issues)


def test_multiple_rule_violations(engine, record):
    invalid_record = replace(
        record,
        currency="XYZ",
        department="Unknown",
        invoice_number=None,
    )

    result = engine.validate([invalid_record])

    rule_ids = {issue.rule_id for issue in result.results[0].issues}

    assert {"BR-001", "BR-007", "BR-012"} <= rule_ids
    assert result.exception_count == 3


def test_disabled_rule(settings, record):
    settings.rules["BR-007"].enabled = False

    engine = FinancialValidationEngine(settings)

    result = engine.validate([replace(record, currency="XYZ")])

    assert result.valid_records == 1


def test_disabled_duplicate_rule(settings, record):
    settings.rules["BR-002"].enabled = False

    engine = FinancialValidationEngine(settings)

    result = engine.validate([record, record])

    assert result.valid_records == 2


def test_configurable_severity(settings, record):
    settings.rules["BR-007"].severity = Severity.CRITICAL

    engine = FinancialValidationEngine(settings)

    result = engine.validate([replace(record, currency="XYZ")])

    assert result.results[0].issues[0].severity == Severity.CRITICAL


def test_configurable_currency(settings, record):
    settings.validation.allowed_currencies.append("GBP")

    engine = FinancialValidationEngine(settings)

    result = engine.validate([replace(record, currency="GBP")])

    assert result.valid_records == 1


def test_invalid_due_date(engine, record):
    result = engine.validate([replace(record, due_date="INVALID")])

    assert any(issue.rule_id == "BR-009" for issue in result.results[0].issues)


def test_invalid_amount_skips_dependent_rule(engine, record):
    result = engine.validate([replace(record, invoice_amount="INVALID")])

    rule_ids = {issue.rule_id for issue in result.results[0].issues}

    assert "BR-005" in rule_ids
    assert "BR-014" not in rule_ids


@pytest.mark.parametrize(
    "amount",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
        Decimal("0"),
    ],
)
def test_invalid_invoice_amount_boundaries(
    engine,
    record,
    amount,
):
    result = engine.validate([replace(record, invoice_amount=amount)])

    assert any(issue.rule_id == "BR-005" for issue in result.results[0].issues)


def test_empty_batch(engine):
    result = engine.validate([])

    assert result.total_records == 0
    assert result.exception_count == 0


def test_source_row_numbering(engine, record):
    second = replace(
        record,
        transaction_id="TXN-000002",
    )

    result = engine.validate([record, second])

    assert result.results[0].source_row == 2
    assert result.results[1].source_row == 3


def test_unique_execution_identifiers(engine, record):
    first = engine.validate([record])
    second = engine.validate([record])

    assert first.run_id != second.run_id
