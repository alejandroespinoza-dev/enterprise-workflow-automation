"""Command-line utility for generating synthetic financial datasets."""

import argparse
from pathlib import Path
from time import perf_counter

from enterprise_automation.infrastructure.dataset_exporter import (
    DatasetExporter,
)
from enterprise_automation.infrastructure.synthetic_data import (
    GenerationConfig,
    SyntheticDataGenerator,
)


def parse_arguments() -> argparse.Namespace:
    """Parse command-line generation arguments."""
    parser = argparse.ArgumentParser(
        description=("Generate reproducible synthetic financial datasets.")
    )

    parser.add_argument(
        "--records",
        type=int,
        default=1000,
        help="Number of records to generate (default: 1000).",
    )

    parser.add_argument(
        "--error-rate",
        type=float,
        default=0.10,
        help="Anomaly injection rate from 0 to 1 (default: 0.10).",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed (default: 42).",
    )

    parser.add_argument(
        "--format",
        choices=("csv", "excel", "both"),
        default="both",
        help="Output file format (default: both).",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/synthetic"),
        help="Destination directory for generated files.",
    )

    return parser.parse_args()


def main() -> int:
    """Generate and export a synthetic dataset."""
    args = parse_arguments()

    try:
        config = GenerationConfig(
            record_count=args.records,
            error_rate=args.error_rate,
            seed=args.seed,
        )
    except ValueError as error:
        print(f"Configuration error: {error}")
        return 1

    start_time = perf_counter()

    generator = SyntheticDataGenerator(config)
    dataset = generator.generate()

    exporter = DatasetExporter()

    error_label = format(
        config.error_rate,
        ".15g",
    ).replace(".", "p")

    base_name = (
        f"financial_records_{config.record_count}"
        f"_seed_{config.seed}_errors_{error_label}"
    )

    output_paths = []

    if args.format in ("csv", "both"):
        output_paths.append(
            exporter.export_csv(
                dataset,
                args.output_dir / f"{base_name}.csv",
            )
        )

    if args.format in ("excel", "both"):
        output_paths.append(
            exporter.export_excel(
                dataset,
                args.output_dir / f"{base_name}.xlsx",
            )
        )

    output_paths.append(
        exporter.export_manifest(
            dataset,
            args.output_dir / f"{base_name}_manifest.json",
        )
    )

    elapsed_seconds = perf_counter() - start_time

    print("\n" + "=" * 60)
    print("ENTERPRISE WORKFLOW AUTOMATION")
    print("Synthetic Financial Dataset Generator")
    print("=" * 60)

    print(f"Total records:       {len(dataset.records):,}")
    print(f"Random seed:         {config.seed}")
    print(f"Requested error rate:{config.error_rate:>8.2%}")
    print(f"Modified records:    {dataset.injected_record_count:,}")
    print(f"Injected anomalies:  {len(dataset.anomalies):,}")
    print(f"Execution time:      {elapsed_seconds:.3f} seconds")

    print("\nGenerated files:")

    for path in output_paths:
        print(f" - {path}")

    print("\nDataset generation completed successfully.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
