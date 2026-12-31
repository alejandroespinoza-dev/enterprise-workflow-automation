"""Coordinate financial validation and report generation."""

from dataclasses import dataclass
from pathlib import Path

from enterprise_automation.application.ports import ReportGenerator
from enterprise_automation.application.workflow import (
    ValidationWorkflow,
)
from enterprise_automation.domain.models import BatchValidationResult


@dataclass(frozen=True, slots=True)
class ReportingWorkflowResult:
    """Result of a complete validation and reporting execution."""

    validation_result: BatchValidationResult
    report_path: Path


class ReportingWorkflow:
    """Coordinate validation and report generation."""

    def __init__(
        self,
        validation_workflow: ValidationWorkflow,
        report_generator: ReportGenerator,
    ) -> None:
        self.validation_workflow = validation_workflow
        self.report_generator = report_generator

    def execute(
        self,
        input_path: Path,
        output_directory: Path,
    ) -> ReportingWorkflowResult:
        """Validate a dataset and generate its report."""
        result = self.validation_workflow.execute(input_path)

        output_path = output_directory / f"financial_validation_{result.run_id}.xlsx"

        report_path = self.report_generator.generate(
            result,
            output_path,
        )

        return ReportingWorkflowResult(
            validation_result=result,
            report_path=report_path,
        )
