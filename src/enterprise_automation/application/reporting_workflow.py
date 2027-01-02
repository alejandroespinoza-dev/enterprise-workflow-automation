"""Coordinate financial validation and report generation."""

import logging
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from enterprise_automation.application.ports import ReportGenerator
from enterprise_automation.application.workflow import (
    ValidationWorkflow,
)
from enterprise_automation.domain.models import BatchValidationResult

logger = logging.getLogger(__name__)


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
        *,
        execution_id: str | None = None,
    ) -> ReportingWorkflowResult:
        """Validate a dataset and generate its report."""
        execution_id = execution_id or str(uuid4())

        started_at = perf_counter()
        stage = "validation"

        context = {
            "execution_id": execution_id,
        }

        logger.info(
            "workflow_started",
            extra=context,
        )

        try:
            logger.info(
                "validation_started",
                extra=context,
            )

            result = self.validation_workflow.execute(input_path)

            context = {
                **context,
                "run_id": str(result.run_id),
            }

            logger.info(
                "validation_completed",
                extra={
                    **context,
                    "total_records": result.total_records,
                    "valid_records": result.valid_records,
                    "invalid_records": result.invalid_records,
                    "exception_count": result.exception_count,
                    "elapsed_seconds": round(
                        result.elapsed_seconds,
                        6,
                    ),
                },
            )

            stage = "report_generation"

            output_path = (
                output_directory / f"financial_validation_{result.run_id}.xlsx"
            )

            report_started_at = perf_counter()

            logger.info(
                "report_generation_started",
                extra={
                    **context,
                    "output_format": "xlsx",
                },
            )

            report_path = self.report_generator.generate(
                result,
                output_path,
            )

            logger.info(
                "report_generation_completed",
                extra={
                    **context,
                    "elapsed_seconds": round(
                        perf_counter() - report_started_at,
                        6,
                    ),
                },
            )

            logger.info(
                "workflow_completed",
                extra={
                    **context,
                    "status": "completed",
                    "elapsed_seconds": round(
                        perf_counter() - started_at,
                        6,
                    ),
                },
            )

            return ReportingWorkflowResult(
                validation_result=result,
                report_path=report_path,
            )

        except Exception as error:
            logger.error(
                "workflow_failed",
                extra={
                    **context,
                    "stage": stage,
                    "error_type": type(error).__name__,
                    "elapsed_seconds": round(
                        perf_counter() - started_at,
                        6,
                    ),
                    "status": "failed",
                },
            )

            raise
