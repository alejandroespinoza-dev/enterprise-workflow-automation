"""Generate Excel reports with structured operational logging."""

import argparse
import logging
import os
import sys
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from enterprise_automation.application.reporting_workflow import (
    ReportingWorkflow,
)
from enterprise_automation.application.workflow import (
    ValidationWorkflow,
)
from enterprise_automation.domain.validation import (
    FinancialValidationEngine,
)
from enterprise_automation.infrastructure.configuration import (
    load_settings,
)
from enterprise_automation.infrastructure.error_handling import (
    ExitCode,
    classify_error,
)
from enterprise_automation.infrastructure.logging_config import (
    ALLOWED_LOG_LEVELS,
    close_logging,
    configure_logging,
)
from enterprise_automation.infrastructure.normalization import (
    FinancialRecordNormalizer,
)
from enterprise_automation.infrastructure.readers import (
    get_dataset_reader,
)
from enterprise_automation.infrastructure.reporting import (
    ExcelReportGenerator,
)

logger = logging.getLogger("enterprise_automation.cli")


def parse_arguments(
    argv: list[str] | None = None,
) -> argparse.Namespace:
    """Parse report generation arguments."""
    parser = argparse.ArgumentParser(
        description=("Validate financial records and generate an Excel report.")
    )

    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Input CSV or XLSX dataset.",
    )

    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/validation_rules.yaml"),
        help="Business rule configuration file.",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output/reports"),
        help="Directory for generated Excel reports.",
    )

    parser.add_argument(
        "--log-dir",
        type=Path,
        default=Path(os.getenv("LOG_DIR", "logs")),
        help="Directory for application logs.",
    )

    parser.add_argument(
        "--log-level",
        type=str.upper,
        choices=sorted(ALLOWED_LOG_LEVELS),
        default=os.getenv("LOG_LEVEL", "INFO"),
        help="Minimum logging level.",
    )

    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Disable console logging.",
    )

    return parser.parse_args(argv)


def main(
    argv: list[str] | None = None,
) -> int:
    """Execute financial validation and reporting."""
    args = parse_arguments(argv)

    execution_id = str(uuid4())
    start_time = perf_counter()
    stage = "initialization"

    logging_ready = False

    try:
        configure_logging(
            log_directory=args.log_dir,
            level=args.log_level,
            max_bytes=int(os.getenv("LOG_MAX_BYTES", "5242880")),
            backup_count=int(os.getenv("LOG_BACKUP_COUNT", "5")),
            console=not args.quiet,
        )

        logging_ready = True

        input_format = args.input.suffix.lower()

        if input_format not in {".csv", ".xlsx"}:
            input_format = "unsupported"

        logger.info(
            "application_started",
            extra={
                "execution_id": execution_id,
                "input_format": input_format,
            },
        )

        stage = "input_validation"

        if not args.input.is_file():
            raise FileNotFoundError("Input dataset was not found.")

        if not args.config.is_file():
            raise FileNotFoundError("Configuration file was not found.")

        stage = "initialization"

        settings = load_settings(args.config)

        validation_workflow = ValidationWorkflow(
            reader=get_dataset_reader(args.input),
            normalizer=FinancialRecordNormalizer(),
            engine=FinancialValidationEngine(settings),
        )

        workflow = ReportingWorkflow(
            validation_workflow=validation_workflow,
            report_generator=ExcelReportGenerator(),
        )

        stage = "processing"

        execution = workflow.execute(
            input_path=args.input,
            output_directory=args.output_dir,
            execution_id=execution_id,
        )

        result = execution.validation_result

        total_elapsed = perf_counter() - start_time

        logger.info(
            "application_completed",
            extra={
                "execution_id": execution_id,
                "run_id": str(result.run_id),
                "total_records": result.total_records,
                "valid_records": result.valid_records,
                "invalid_records": result.invalid_records,
                "exception_count": result.exception_count,
                "elapsed_seconds": round(total_elapsed, 6),
                "exit_code": int(ExitCode.SUCCESS),
                "status": "completed",
            },
        )

        print("\n" + "=" * 60)
        print("ENTERPRISE WORKFLOW AUTOMATION")
        print("Financial Report Generation")
        print("=" * 60)

        print(f"Execution ID:     {execution_id}")
        print(f"Run ID:           {result.run_id}")
        print(f"Total records:    {result.total_records:,}")
        print(f"Valid records:    {result.valid_records:,}")
        print(f"Invalid records:  {result.invalid_records:,}")
        print(f"Exceptions:       {result.exception_count:,}")

        print(f"Validation rate:  {result.validation_rate:.2f}%")

        print(f"Validation time:  {result.elapsed_seconds:.4f} seconds")

        print(f"Total time:       {total_elapsed:.4f} seconds")

        print("\nREPORT GENERATED SUCCESSFULLY")
        print("-" * 60)
        print(f"Report: {execution.report_path.resolve()}")

        return int(ExitCode.SUCCESS)

    except KeyboardInterrupt:
        if logging_ready:
            logger.warning(
                "application_interrupted",
                extra={
                    "execution_id": execution_id,
                    "stage": stage,
                    "exit_code": int(ExitCode.INTERRUPTED),
                    "status": "interrupted",
                },
            )

        print(
            "Execution interrupted by the user.",
            file=sys.stderr,
        )

        return int(ExitCode.INTERRUPTED)

    except Exception as error:
        details = classify_error(
            error,
            stage=stage,
        )

        if logging_ready:
            logger.error(
                "application_failed",
                extra={
                    "execution_id": execution_id,
                    "stage": stage,
                    "error_type": details.error_type,
                    "error_code": details.code,
                    "exit_code": int(details.exit_code),
                    "elapsed_seconds": round(
                        perf_counter() - start_time,
                        6,
                    ),
                    "status": "failed",
                },
            )

        print(
            f"Error [{details.code}]: {details.message}",
            file=sys.stderr,
        )

        print(
            f"Execution ID: {execution_id}",
            file=sys.stderr,
        )

        return int(details.exit_code)

    finally:
        if logging_ready:
            close_logging()


if __name__ == "__main__":
    raise SystemExit(main())
