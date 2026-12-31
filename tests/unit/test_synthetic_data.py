"""Unit tests for synthetic financial dataset generation."""

from datetime import date
from decimal import Decimal

import pytest

from enterprise_automation.infrastructure.synthetic_data import (
    DEPARTMENTS,
    FIELD_NAMES,
    RULE_IDS,
    GenerationConfig,
    SyntheticDataGenerator,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "record_count",
    [1, 10, 100, 1000],
)
def test_requested_record_count(record_count):
    config = GenerationConfig(
        record_count=record_count,
        error_rate=0,
    )

    dataset = SyntheticDataGenerator(config).generate()

    assert len(dataset.records) == record_count


@pytest.mark.parametrize(
    "record_count",
    [0, -1, 100001],
)
def test_invalid_record_count(record_count):
    with pytest.raises(ValueError):
        GenerationConfig(record_count=record_count)


@pytest.mark.parametrize(
    "error_rate",
    [-0.1, 1.1, float("nan")],
)
def test_invalid_error_rate(error_rate):
    with pytest.raises(ValueError):
        GenerationConfig(error_rate=error_rate)


def test_same_seed_produces_same_dataset():
    config = GenerationConfig(
        record_count=100,
        error_rate=0.20,
        seed=42,
    )

    first = SyntheticDataGenerator(config).generate()
    second = SyntheticDataGenerator(config).generate()

    assert first.records == second.records
    assert first.anomalies == second.anomalies


def test_repeated_generation_is_reproducible():
    generator = SyntheticDataGenerator(GenerationConfig(record_count=100))

    first = generator.generate()
    second = generator.generate()

    assert first.records == second.records
    assert first.anomalies == second.anomalies


def test_different_seeds_produce_different_records():
    first = SyntheticDataGenerator(
        GenerationConfig(record_count=100, seed=42)
    ).generate()

    second = SyntheticDataGenerator(
        GenerationConfig(record_count=100, seed=99)
    ).generate()

    assert first.records != second.records


def test_records_contain_expected_fields():
    dataset = SyntheticDataGenerator(GenerationConfig(record_count=100)).generate()

    for record in dataset.records:
        assert tuple(record) == FIELD_NAMES


def test_zero_error_rate_produces_no_anomalies():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0,
        )
    ).generate()

    assert dataset.anomalies == []
    assert dataset.injected_record_count == 0


@pytest.mark.parametrize(
    ("error_rate", "expected_count"),
    [
        (0.05, 5),
        (0.10, 10),
        (0.20, 20),
        (0.50, 50),
        (1.00, 100),
    ],
)
def test_controlled_anomaly_count(error_rate, expected_count):
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=error_rate,
        )
    ).generate()

    assert len(dataset.anomalies) == expected_count
    assert dataset.injected_record_count == expected_count


def test_all_business_rules_are_represented():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=1000,
            error_rate=0.20,
        )
    ).generate()

    generated_rules = {anomaly.rule_id for anomaly in dataset.anomalies}

    assert generated_rules == set(RULE_IDS)


def test_valid_records_have_unique_transaction_ids():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=1000,
            error_rate=0,
        )
    ).generate()

    identifiers = [record["transaction_id"] for record in dataset.records]

    assert len(set(identifiers)) == len(identifiers)


def test_valid_records_have_positive_invoice_amounts():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0,
        )
    ).generate()

    for record in dataset.records:
        assert Decimal(record["invoice_amount"]) > 0


def test_valid_records_have_consistent_dates():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0,
        )
    ).generate()

    for record in dataset.records:
        transaction_date = date.fromisoformat(record["transaction_date"])

        due_date = date.fromisoformat(record["due_date"])

        assert due_date >= transaction_date


def test_valid_records_have_recognized_departments():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0,
        )
    ).generate()

    for record in dataset.records:
        assert record["department"] in DEPARTMENTS


def test_approved_records_have_consistent_amounts():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0,
        )
    ).generate()

    for record in dataset.records:
        if record["approval_status"] == "Approved":
            assert record["approved_amount"] == record["invoice_amount"]
            assert record["document_reference"]


def test_paid_records_are_approved():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=100,
            error_rate=0,
        )
    ).generate()

    for record in dataset.records:
        if record["payment_status"] == "Paid":
            assert record["approval_status"] == "Approved"


def test_manifest_matches_injected_values():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=1000,
            error_rate=0.20,
        )
    ).generate()

    for anomaly in dataset.anomalies:
        record = dataset.records[anomaly.source_row - 2]

        assert record[anomaly.field_name] == anomaly.injected_value


def test_duplicate_transaction_references_existing_record():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=1000,
            error_rate=0.20,
        )
    ).generate()

    duplicates = [
        anomaly for anomaly in dataset.anomalies if anomaly.rule_id == "BR-002"
    ]

    assert duplicates

    for anomaly in duplicates:
        modified = dataset.records[anomaly.source_row - 2]

        reference = dataset.records[anomaly.related_source_row - 2]

        assert modified["transaction_id"] == reference["transaction_id"]


def test_single_record_with_full_error_rate():
    dataset = SyntheticDataGenerator(
        GenerationConfig(
            record_count=1,
            error_rate=1,
        )
    ).generate()

    assert len(dataset.records) == 1
    assert len(dataset.anomalies) == 1
    assert dataset.anomalies[0].rule_id != "BR-002"
