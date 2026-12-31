"""Generate Excel reports from financial datasets."""

import argparse
import sys
from pathlib import Path
from time import perf_counter

from enterprise_automation.application.reporting_workflow import (
    ReportingWorkflow,
)
from enterprise_automation.application.workflow import (
    ValidationWorkflow,
)
from enterprise_automation.domain.exceptions import AutomationError
from enterprise_automation.domain.validation import (
    FinancialValidationEngine,
)
from enterprise_automation.infrastructure.configuration import (
    load_settings,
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


def parse_arguments() -> argparse.Namespace:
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

    return parser.parse_args()


def main() -> int:
    """Execute financial validation and reporting."""
    args = parse_arguments()

    start_time = perf_counter()

    try:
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

        execution = workflow.execute(
            input_path=args.input,
            output_directory=args.output_dir,
        )

    except AutomationError as error:
        print(
            f"Application error: {error}",
            file=sys.stderr,
        )

        return 1

    result = execution.validation_result

    print("\n" + "=" * 60)
    print("ENTERPRISE WORKFLOW AUTOMATION")
    print("Financial Report Generation")
    print("=" * 60)

    print(f"Run ID:           {result.run_id}")
    print(f"Input file:       {args.input}")
    print(f"Total records:    {result.total_records:,}")
    print(f"Valid records:    {result.valid_records:,}")
    print(f"Invalid records:  {result.invalid_records:,}")
    print(f"Exceptions:       {result.exception_count:,}")
    print(f"Validation rate:  {result.validation_rate:.2f}%")
    print(f"Validation time:  {result.elapsed_seconds:.4f} seconds")
    print(f"Total time:       {perf_counter() - start_time:.4f} seconds")

    print("\nREPORT GENERATED SUCCESSFULLY")
    print("-" * 60)
    print(f"Report: {execution.report_path.resolve()}")
    print(f"File size: {execution.report_path.stat().st_size / 1024:,.2f} KB")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
