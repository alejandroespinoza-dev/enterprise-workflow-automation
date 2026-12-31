"""Application ports for external service implementations."""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Protocol

from enterprise_automation.domain.models import (
    BatchValidationResult,
    FinancialRecord,
    ValidationIssue,
)


class DatasetReader(Protocol):
    """Contract for reading structured financial datasets."""

    def read(
        self,
        file_path: Path,
    ) -> Sequence[Mapping[str, object]]:
        """Read a dataset and return its raw records."""
        ...


class RecordNormalizer(Protocol):
    """Contract for transforming raw financial records."""

    def normalize(
        self,
        raw_record: Mapping[str, object],
    ) -> FinancialRecord:
        """Convert a raw record into a domain model."""
        ...


class BusinessRule(Protocol):
    """Contract implemented by individual business rules."""

    @property
    def rule_id(self) -> str:
        """Return the unique identifier of the rule."""
        ...

    def validate(
        self,
        record: FinancialRecord,
    ) -> tuple[ValidationIssue, ...]:
        """Evaluate a record and return detected issues."""
        ...


class ValidationEngine(Protocol):
    """Contract for validating a financial dataset."""

    def validate(
        self,
        records: Sequence[FinancialRecord],
    ) -> BatchValidationResult:
        """Validate all records and return aggregated results."""
        ...


class ReportGenerator(Protocol):
    """Contract for generating validation reports."""

    def generate(
        self,
        result: BatchValidationResult,
        output_path: Path,
    ) -> Path:
        """Generate a report and return its output path."""
        ...
