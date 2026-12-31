"""Configurable financial business validation strategies."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from enterprise_automation.domain.models import (
    FinancialRecord,
    ValidationIssue,
)
from enterprise_automation.domain.settings import (
    EngineSettings,
    ValidationSettings,
)

type Violation = tuple[str, str, str | None]
type RuleCheck = Callable[
    [FinancialRecord, ValidationSettings],
    list[Violation],
]


def required_fields(record, settings):
    return [
        (name, "Required field is missing.", "Nonempty value")
        for name in settings.required_fields
        if getattr(record, name) in (None, "")
    ]


def transaction_format(record, settings):
    value = record.transaction_id

    if value and not re.fullmatch(settings.transaction_id_pattern, value):
        return [
            (
                "transaction_id",
                "Invalid transaction identifier format.",
                settings.transaction_id_pattern,
            )
        ]

    return []


def invoice_format(record, settings):
    value = record.invoice_number

    if value and not re.fullmatch(settings.invoice_number_pattern, value):
        return [
            (
                "invoice_number",
                "Invalid invoice identifier format.",
                settings.invoice_number_pattern,
            )
        ]

    return []


def positive_invoice_amount(record, settings):
    value = record.invoice_amount

    if value is None:
        return []

    if not isinstance(value, Decimal) or not value.is_finite() or value <= 0:
        return [
            (
                "invoice_amount",
                "Invoice amount must be a positive number.",
                "Greater than zero",
            )
        ]

    return []


def valid_approved_amount(record, settings):
    value = record.approved_amount

    if value is None:
        return []

    if not isinstance(value, Decimal) or not value.is_finite() or value < 0:
        return [
            (
                "approved_amount",
                "Approved amount must be numeric and nonnegative.",
                "Greater than or equal to zero",
            )
        ]

    return []


def allowed_currency(record, settings):
    value = record.currency

    if value and value not in settings.allowed_currencies:
        return [
            (
                "currency",
                "Unsupported currency.",
                ", ".join(settings.allowed_currencies),
            )
        ]

    return []


def valid_transaction_date(record, settings):
    value = record.transaction_date

    if value is not None and not isinstance(value, date):
        return [
            (
                "transaction_date",
                "Invalid transaction date.",
                "YYYY-MM-DD",
            )
        ]

    return []


def consistent_due_date(record, settings):
    due = record.due_date
    transaction = record.transaction_date

    if due is None:
        return []

    if not isinstance(due, date):
        return [
            (
                "due_date",
                "Invalid due date.",
                "YYYY-MM-DD",
            )
        ]

    if isinstance(transaction, date) and due < transaction:
        return [
            (
                "due_date",
                "Due date precedes transaction date.",
                f"On or after {transaction.isoformat()}",
            )
        ]

    return []


def allowed_approval_status(record, settings):
    value = record.approval_status

    if value and value not in settings.allowed_approval_statuses:
        return [
            (
                "approval_status",
                "Unsupported approval status.",
                ", ".join(settings.allowed_approval_statuses),
            )
        ]

    return []


def allowed_payment_status(record, settings):
    value = record.payment_status

    if value and value not in settings.allowed_payment_statuses:
        return [
            (
                "payment_status",
                "Unsupported payment status.",
                ", ".join(settings.allowed_payment_statuses),
            )
        ]

    return []


def recognized_department(record, settings):
    value = record.department

    if value and value not in settings.allowed_departments:
        return [
            (
                "department",
                "Unrecognized business department.",
                ", ".join(settings.allowed_departments),
            )
        ]

    return []


def required_document(record, settings):
    if record.approval_status == "Approved" and not record.document_reference:
        return [
            (
                "document_reference",
                "Approved records require a document reference.",
                "Nonempty document reference",
            )
        ]

    return []


def consistent_approved_amount(record, settings):
    invoice = record.invoice_amount
    approved = record.approved_amount

    if record.approval_status != "Approved":
        return []

    if not (
        isinstance(invoice, Decimal)
        and isinstance(approved, Decimal)
        and invoice.is_finite()
        and approved.is_finite()
        and invoice > 0
        and approved >= 0
    ):
        return []

    if invoice != approved:
        return [
            (
                "approved_amount",
                "Approved amount does not match invoice amount.",
                str(invoice),
            )
        ]

    return []


def paid_requires_approval(record, settings):
    if (
        record.payment_status == "Paid"
        and record.approval_status in settings.allowed_approval_statuses
        and record.approval_status != "Approved"
    ):
        return [
            (
                "approval_status",
                "Paid records must have approved status.",
                "Approved",
            )
        ]

    return []


RULE_CHECKS: dict[str, RuleCheck] = {
    "BR-001": required_fields,
    "BR-003": transaction_format,
    "BR-004": invoice_format,
    "BR-005": positive_invoice_amount,
    "BR-006": valid_approved_amount,
    "BR-007": allowed_currency,
    "BR-008": valid_transaction_date,
    "BR-009": consistent_due_date,
    "BR-010": allowed_approval_status,
    "BR-011": allowed_payment_status,
    "BR-012": recognized_department,
    "BR-013": required_document,
    "BR-014": consistent_approved_amount,
    "BR-015": paid_requires_approval,
}


@dataclass(frozen=True, slots=True)
class ConfiguredBusinessRule:
    """Execute an individual configurable validation strategy."""

    rule_id: str
    check: RuleCheck
    settings: EngineSettings

    def validate(
        self,
        record: FinancialRecord,
    ) -> tuple[ValidationIssue, ...]:
        """Return structured violations for the financial record."""
        rule_settings = self.settings.rules[self.rule_id]

        if not rule_settings.enabled:
            return ()

        violations = self.check(
            record,
            self.settings.validation,
        )

        issues = []

        for field_name, message, expected in violations:
            actual = getattr(record, field_name)

            issues.append(
                ValidationIssue(
                    rule_id=self.rule_id,
                    field_name=field_name,
                    message=message,
                    severity=rule_settings.severity,
                    actual_value=(str(actual) if actual is not None else None),
                    expected_value=expected,
                )
            )

        return tuple(issues)


def build_rules(
    settings: EngineSettings,
) -> tuple[ConfiguredBusinessRule, ...]:
    """Build all enabled record-level validation strategies."""
    return tuple(
        ConfiguredBusinessRule(
            rule_id=rule_id,
            check=check,
            settings=settings,
        )
        for rule_id, check in RULE_CHECKS.items()
        if settings.rules[rule_id].enabled
    )
