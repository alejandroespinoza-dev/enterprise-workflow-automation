"""Core domain models for financial workflow automation."""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from uuid import uuid4

from enterprise_automation.domain.enums import (
    Severity,
    ValidationStatus,
)


@dataclass(frozen=True, slots=True)
class FinancialRecord:
    """A normalized financial record awaiting business validation."""

    transaction_id: str | None
    invoice_number: str | None
    vendor_id: str | None
    vendor_name: str | None
    department: str | None
    transaction_date: date | str | None
    due_date: date | str | None
    currency: str | None
    invoice_amount: Decimal | str | None
    approved_amount: Decimal | str | None
    approval_status: str | None
    document_reference: str | None
    payment_status: str | None
    processed_by: str | None


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    """A business rule violation detected in a financial record."""

    rule_id: str
    field_name: str
    message: str
    severity: Severity
    actual_value: str | None = None
    expected_value: str | None = None


@dataclass(frozen=True, slots=True)
class RecordValidationResult:
    """Validation outcome for an individual financial record."""

    record: FinancialRecord
    source_row: int
    issues: tuple[ValidationIssue, ...] = field(default_factory=tuple)

    @property
    def is_valid(self) -> bool:
        """Return whether the record passed all validation rules."""
        return not self.issues

    @property
    def status(self) -> ValidationStatus:
        """Return the calculated validation status."""
        if self.is_valid:
            return ValidationStatus.VALID

        return ValidationStatus.INVALID

    @property
    def exception_count(self) -> int:
        """Return the number of detected rule violations."""
        return len(self.issues)


@dataclass(frozen=True, slots=True)
class BatchValidationResult:
    """Aggregated validation results for an entire dataset."""

    results: tuple[RecordValidationResult, ...] = field(default_factory=tuple)
    run_id: str = field(default_factory=lambda: str(uuid4()))
    elapsed_seconds: float = 0.0

    @property
    def total_records(self) -> int:
        """Return the total number of processed records."""
        return len(self.results)

    @property
    def valid_records(self) -> int:
        """Return the number of valid records."""
        return sum(result.is_valid for result in self.results)

    @property
    def invalid_records(self) -> int:
        """Return the number of invalid records."""
        return self.total_records - self.valid_records

    @property
    def exception_count(self) -> int:
        """Return the total number of validation issues."""
        return sum(result.exception_count for result in self.results)

    @property
    def validation_rate(self) -> float:
        """Return the percentage of valid records."""
        if self.total_records == 0:
            return 0.0

        return self.valid_records / self.total_records * 100

    @property
    def valid_results(self) -> tuple[RecordValidationResult, ...]:
        """Return all successfully validated records."""
        return tuple(result for result in self.results if result.is_valid)

    @property
    def invalid_results(self) -> tuple[RecordValidationResult, ...]:
        """Return all records containing validation issues."""
        return tuple(result for result in self.results if not result.is_valid)
