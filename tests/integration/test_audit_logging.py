"""End-to-end tests for operational audit logging."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from enterprise_automation.infrastructure.dataset_exporter import (
    DatasetExporter,
)
from enterprise_automation.infrastructure.synthetic_data import (
    GenerationConfig,
    SyntheticDataGenerator,
)

pytestmark = pytest.mark.integration

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SCRIPT_PATH = PROJECT_ROOT / "scripts" / "generate_report.py"

CONFIG_PATH = PROJECT_ROOT / "config" / "validation_rules.yaml"


@pytest.fixture
def input_dataset(tmp_path):
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0.20,
            seed=42,
        )
    ).generate()

    path = tmp_path / "records.csv"

    DatasetExporter.export_csv(
        dataset,
        path,
    )

    return path


def execute_cli(
    input_path,
    tmp_path,
    *extra_arguments,
):
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT_PATH),
            "--input",
            str(input_path),
            "--config",
            str(CONFIG_PATH),
            "--output-dir",
            str(tmp_path / "reports"),
            "--log-dir",
            str(tmp_path / "logs"),
            "--log-level",
            "INFO",
            *extra_arguments,
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def read_events(tmp_path):
    path = tmp_path / "logs" / "application.jsonl"

    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def test_successful_execution_events(
    tmp_path,
    input_dataset,
):
    process = execute_cli(
        input_dataset,
        tmp_path,
    )

    assert process.returncode == 0

    events = read_events(tmp_path)

    names = [event["event"] for event in events]

    assert names == [
        "application_started",
        "workflow_started",
        "validation_started",
        "validation_completed",
        "report_generation_started",
        "report_generation_completed",
        "workflow_completed",
        "application_completed",
    ]


def test_execution_identifier_consistency(
    tmp_path,
    input_dataset,
):
    process = execute_cli(
        input_dataset,
        tmp_path,
    )

    assert process.returncode == 0

    events = read_events(tmp_path)

    execution_ids = {event["execution_id"] for event in events}

    assert len(execution_ids) == 1


def test_validation_run_identifier(
    tmp_path,
    input_dataset,
):
    process = execute_cli(
        input_dataset,
        tmp_path,
    )

    assert process.returncode == 0

    events = read_events(tmp_path)

    run_ids = {event["run_id"] for event in events if "run_id" in event}

    assert len(run_ids) == 1

    run_id = next(iter(run_ids))

    expected_report = tmp_path / "reports" / f"financial_validation_{run_id}.xlsx"

    assert expected_report.exists()


def test_validation_metrics_in_logs(
    tmp_path,
    input_dataset,
):
    process = execute_cli(
        input_dataset,
        tmp_path,
    )

    assert process.returncode == 0

    event = next(
        event
        for event in read_events(tmp_path)
        if event["event"] == "validation_completed"
    )

    assert event["total_records"] == 100

    assert event["valid_records"] + event["invalid_records"] == 100

    assert event["exception_count"] >= event["invalid_records"]


def test_missing_input_file(tmp_path):
    process = execute_cli(
        tmp_path / "missing.csv",
        tmp_path,
    )

    assert process.returncode == 3

    events = read_events(tmp_path)

    assert events[-1]["event"] == "application_failed"
    assert events[-1]["error_code"] == "FILE_NOT_FOUND"


def test_report_generation_failure(
    tmp_path,
    input_dataset,
):
    blocked_path = tmp_path / "blocked"

    blocked_path.write_text(
        "Not a directory",
        encoding="utf-8",
    )

    process = execute_cli(
        input_dataset,
        tmp_path,
        "--output-dir",
        str(blocked_path),
    )

    assert process.returncode == 6

    events = read_events(tmp_path)

    names = [event["event"] for event in events]

    assert "workflow_failed" in names
    assert "application_failed" in names
    assert "application_completed" not in names

    assert events[-1]["error_code"] == ("REPORT_GENERATION_ERROR")


def test_quiet_mode_preserves_file_logging(
    tmp_path,
    input_dataset,
):
    process = execute_cli(
        input_dataset,
        tmp_path,
        "--quiet",
    )

    assert process.returncode == 0
    assert process.stderr == ""

    events = read_events(tmp_path)

    assert events[-1]["event"] == "application_completed"


def test_warning_level_filters_info_events(
    tmp_path,
    input_dataset,
):
    process = execute_cli(
        input_dataset,
        tmp_path,
        "--log-level",
        "WARNING",
    )

    assert process.returncode == 0
    assert read_events(tmp_path) == []


def test_unique_execution_identifiers(
    tmp_path,
    input_dataset,
):
    first = execute_cli(
        input_dataset,
        tmp_path,
    )

    second = execute_cli(
        input_dataset,
        tmp_path,
    )

    assert first.returncode == 0
    assert second.returncode == 0

    events = read_events(tmp_path)

    execution_ids = {event["execution_id"] for event in events}

    assert len(execution_ids) == 2


def test_private_input_path_is_not_logged(
    tmp_path,
):
    private_path = tmp_path / "private-financial-information.csv"

    process = execute_cli(
        private_path,
        tmp_path,
    )

    assert process.returncode == 3

    content = (tmp_path / "logs" / "application.jsonl").read_text(encoding="utf-8")

    assert str(private_path) not in content
    assert private_path.name not in content
