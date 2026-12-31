"""Command-line utility for financial dataset validation."""

import argparse
from collections import Counter
from pathlib import Path
from time import perf_counter

from enterprise_automation.application.workflow import ValidationWorkflow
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


def parse_arguments() -> argparse.Namespace:
    """Parse command-line validation arguments."""
    parser = argparse.ArgumentParser(description="Validate a financial dataset.")

    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to the CSV or Excel dataset.",
    )

    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/validation_rules.yaml"),
        help="Path to the validation configuration.",
    )

    parser.add_argument(
        "--show-errors",
        type=int,
        default=10,
        help="Maximum number of invalid records to display.",
    )

    args = parser.parse_args()

    if args.show_errors < 0:
        parser.error("--show-errors cannot be negative.")

    return args


def main() -> int:
    """Execute the financial validation workflow."""
    args = parse_arguments()
    start_time = perf_counter()

    try:
        settings = load_settings(args.config)

        workflow = ValidationWorkflow(
            reader=get_dataset_reader(args.input),
            normalizer=FinancialRecordNormalizer(),
            engine=FinancialValidationEngine(settings),
        )

        result = workflow.execute(args.input)

    except AutomationError as error:
        print(f"Application error: {error}")
        return 1

    elapsed = perf_counter() - start_time

    print("\n" + "=" * 60)
    print("ENTERPRISE WORKFLOW AUTOMATION")
    print("Financial Validation Engine")
    print("=" * 60)

    print(f"Run ID:           {result.run_id}")
    print(f"Input file:       {args.input}")
    print(f"Total records:    {result.total_records:,}")
    print(f"Valid records:    {result.valid_records:,}")
    print(f"Invalid records:  {result.invalid_records:,}")
    print(f"Exceptions:       {result.exception_count:,}")
    print(f"Validation rate:  {result.validation_rate:.2f}%")
    print(f"Validation time:  {result.elapsed_seconds:.4f} seconds")
    print(f"Total time:       {elapsed:.4f} seconds")

    rule_counts = Counter(
        issue.rule_id for item in result.results for issue in item.issues
    )

    print("\nRULE STATISTICS")
    print("-" * 60)

    for rule_id, count in sorted(rule_counts.items()):
        print(f"{rule_id}: {count:,} violations")

    print("\nINVALID RECORDS")
    print("-" * 60)

    for item in result.invalid_results[: args.show_errors]:
        print(f"\nRow {item.source_row} | {item.record.transaction_id}")

        for issue in item.issues:
            print(
                f"  [{issue.rule_id}] "
                f"[{issue.severity.value}] "
                f"{issue.field_name}: {issue.message}"
            )

    print("\nValidation completed successfully.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
