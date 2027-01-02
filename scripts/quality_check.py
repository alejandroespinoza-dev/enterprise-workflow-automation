"""Execute automated project quality gates."""

import argparse
import json
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIRECTORY = PROJECT_ROOT / "output" / "qa"

DEFAULT_COVERAGE_THRESHOLD = 85.0


@dataclass(frozen=True, slots=True)
class QualityGate:
    """Represent a project quality control."""

    name: str
    command: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class QualityGateResult:
    """Represent the execution result of a quality gate."""

    name: str
    return_code: int
    elapsed_seconds: float

    @property
    def passed(self) -> bool:
        """Return whether the quality gate passed."""
        return self.return_code == 0


def coverage_threshold(value: str) -> float:
    """Validate a coverage threshold argument."""
    try:
        threshold = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("Coverage must be a number.") from error

    if not 0 <= threshold <= 100:
        raise argparse.ArgumentTypeError("Coverage must be between 0 and 100.")

    return threshold


def parse_arguments(
    argv: list[str] | None = None,
) -> argparse.Namespace:
    """Parse quality check arguments."""
    parser = argparse.ArgumentParser(description="Run automated project quality gates.")

    parser.add_argument(
        "--min-coverage",
        type=coverage_threshold,
        default=DEFAULT_COVERAGE_THRESHOLD,
        help="Minimum required coverage percentage.",
    )

    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Stop after the first failed quality gate.",
    )

    return parser.parse_args(argv)


def build_quality_gates(
    min_coverage: float,
) -> tuple[QualityGate, ...]:
    """Build the automated quality gate sequence."""
    python = sys.executable

    return (
        QualityGate(
            name="Dependency Integrity",
            command=(
                python,
                "-m",
                "pip",
                "check",
            ),
        ),
        QualityGate(
            name="Static Analysis",
            command=(
                python,
                "-m",
                "ruff",
                "check",
                ".",
            ),
        ),
        QualityGate(
            name="Code Formatting",
            command=(
                python,
                "-m",
                "ruff",
                "format",
                "--check",
                ".",
            ),
        ),
        QualityGate(
            name="Automated Tests and Coverage",
            command=(
                python,
                "-m",
                "pytest",
                "-m",
                "not performance",
                "--cov=enterprise_automation",
                "--cov-branch",
                "--cov-report=term-missing",
                "--cov-report=html",
                "--cov-report=xml:output/qa/coverage.xml",
                "--cov-report=json:output/qa/coverage.json",
                f"--cov-fail-under={min_coverage}",
                "--junitxml=output/qa/test-results.xml",
            ),
        ),
    )


def execute_gate(
    gate: QualityGate,
) -> QualityGateResult:
    """Execute an individual quality gate."""
    print("\n" + "=" * 70, flush=True)
    print(f"QUALITY GATE: {gate.name}", flush=True)
    print("=" * 70, flush=True)

    started_at = perf_counter()

    try:
        process = subprocess.run(
            gate.command,
            cwd=PROJECT_ROOT,
            check=False,
        )
        return_code = process.returncode

    except OSError:
        print(
            "Unable to execute the quality gate.",
            file=sys.stderr,
        )
        return_code = 1

    return QualityGateResult(
        name=gate.name,
        return_code=return_code,
        elapsed_seconds=round(
            perf_counter() - started_at,
            4,
        ),
    )


def export_results(
    results: list[QualityGateResult],
    min_coverage: float,
    expected_gates: int,
) -> Path:
    """Export quality gate results as JSON."""
    completed = len(results) == expected_gates

    passed = completed and all(result.passed for result in results)

    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "python_version": sys.version.split()[0],
        "minimum_coverage": min_coverage,
        "expected_gates": expected_gates,
        "executed_gates": len(results),
        "passed_gates": sum(result.passed for result in results),
        "failed_gates": sum(not result.passed for result in results),
        "overall_status": ("passed" if passed else "failed"),
        "results": [
            {
                **asdict(result),
                "passed": result.passed,
            }
            for result in results
        ],
    }

    report_path = REPORT_DIRECTORY / "quality-summary.json"

    report_path.write_text(
        json.dumps(payload, indent=4),
        encoding="utf-8",
    )

    return report_path


def print_summary(
    results: list[QualityGateResult],
    expected_gates: int,
) -> None:
    """Display a human-readable quality summary."""
    print("\n" + "=" * 70)
    print("ENTERPRISE WORKFLOW AUTOMATION")
    print("QUALITY ASSURANCE SUMMARY")
    print("=" * 70)

    for result in results:
        status = "PASSED" if result.passed else "FAILED"

        print(f"{result.name:<35} {status:<8} {result.elapsed_seconds:>8.2f}s")

    passed = sum(result.passed for result in results)

    failed = len(results) - passed
    skipped = expected_gates - len(results)

    print("-" * 70)
    print(f"Passed gates:  {passed}")
    print(f"Failed gates:  {failed}")
    print(f"Skipped gates: {skipped}")

    overall_passed = failed == 0 and skipped == 0

    print("Overall status: " + ("PASSED" if overall_passed else "FAILED"))


def main(
    argv: list[str] | None = None,
) -> int:
    """Execute all configured quality gates."""
    args = parse_arguments(argv)

    REPORT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Remove stale reports from previous executions.
    for filename in (
        "coverage.xml",
        "coverage.json",
        "test-results.xml",
        "quality-summary.json",
    ):
        (REPORT_DIRECTORY / filename).unlink(missing_ok=True)

    gates = build_quality_gates(args.min_coverage)

    results = []

    for gate in gates:
        result = execute_gate(gate)
        results.append(result)

        if args.fail_fast and not result.passed:
            break

    report_path = export_results(
        results,
        args.min_coverage,
        len(gates),
    )

    print_summary(
        results,
        len(gates),
    )

    print(f"\nQuality report: {report_path}")

    passed = len(results) == len(gates) and all(result.passed for result in results)

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
