"""Application workflow for financial dataset validation."""

from pathlib import Path

from enterprise_automation.application.ports import (
    DatasetReader,
    RecordNormalizer,
    ValidationEngine,
)
from enterprise_automation.domain.models import BatchValidationResult


class ValidationWorkflow:
    """Coordinate financial data ingestion and validation."""

    def __init__(
        self,
        reader: DatasetReader,
        normalizer: RecordNormalizer,
        engine: ValidationEngine,
    ) -> None:
        self.reader = reader
        self.normalizer = normalizer
        self.engine = engine

    def execute(
        self,
        input_path: Path,
    ) -> BatchValidationResult:
        """Read, normalize, and validate a financial dataset."""
        raw_records = self.reader.read(input_path)

        records = [self.normalizer.normalize(raw_record) for raw_record in raw_records]

        return self.engine.validate(records)
