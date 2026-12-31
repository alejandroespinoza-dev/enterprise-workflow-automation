"""Financial business rule validation engine."""

from collections import Counter
from collections.abc import Sequence
from time import perf_counter

from enterprise_automation.domain.models import (
    BatchValidationResult,
    FinancialRecord,
    RecordValidationResult,
    ValidationIssue,
)
from enterprise_automation.domain.rules import build_rules
from enterprise_automation.domain.settings import EngineSettings


class FinancialValidationEngine:
    """Validate financial records using configurable business rules."""

    def __init__(self, settings: EngineSettings) -> None:
        self.settings = settings
        self.rules = build_rules(settings)

    def validate(
        self,
        records: Sequence[FinancialRecord],
    ) -> BatchValidationResult:
        """Validate a complete dataset and aggregate its results."""
        start_time = perf_counter()

        duplicate_settings = self.settings.rules["BR-002"]

        transaction_counts = (
            Counter(
                record.transaction_id for record in records if record.transaction_id
            )
            if duplicate_settings.enabled
            else Counter()
        )

        results = []

        for source_row, record in enumerate(records, start=2):
            issues = []

            for rule in self.rules:
                issues.extend(rule.validate(record))

            if (
                duplicate_settings.enabled
                and record.transaction_id
                and transaction_counts[record.transaction_id] > 1
            ):
                issues.append(
                    ValidationIssue(
                        rule_id="BR-002",
                        field_name="transaction_id",
                        message="Duplicate transaction identifier.",
                        severity=duplicate_settings.severity,
                        actual_value=record.transaction_id,
                        expected_value="Unique transaction identifier",
                    )
                )

            issues.sort(
                key=lambda issue: (
                    issue.rule_id,
                    issue.field_name,
                )
            )

            results.append(
                RecordValidationResult(
                    record=record,
                    source_row=source_row,
                    issues=tuple(issues),
                )
            )

        return BatchValidationResult(
            results=tuple(results),
            elapsed_seconds=perf_counter() - start_time,
        )
