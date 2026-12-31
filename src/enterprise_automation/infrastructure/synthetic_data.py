"""Reproducible synthetic financial dataset generation."""

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from random import Random

from faker import Faker

from enterprise_automation.domain.enums import (
    ApprovalStatus,
    Currency,
    PaymentStatus,
)

DEPARTMENTS = (
    "Finance",
    "Operations",
    "Human Resources",
    "Information Technology",
    "Procurement",
    "Sales",
)

RULE_IDS = tuple(f"BR-{number:03d}" for number in range(1, 16))

FIELD_NAMES = (
    "transaction_id",
    "invoice_number",
    "vendor_id",
    "vendor_name",
    "department",
    "transaction_date",
    "due_date",
    "currency",
    "invoice_amount",
    "approved_amount",
    "approval_status",
    "document_reference",
    "payment_status",
    "processed_by",
)

type RawRecord = dict[str, str | None]


@dataclass(frozen=True, slots=True)
class GenerationConfig:
    """Configuration for synthetic dataset generation."""

    record_count: int = 1000
    error_rate: float = 0.10
    seed: int = 42

    def __post_init__(self) -> None:
        if not 1 <= self.record_count <= 100_000:
            raise ValueError("Record count must be between 1 and 100,000.")

        if not 0 <= self.error_rate <= 1:
            raise ValueError("Error rate must be between 0 and 1.")


@dataclass(frozen=True, slots=True)
class InjectedAnomaly:
    """Description of an intentionally introduced inconsistency."""

    source_row: int
    original_transaction_id: str
    rule_id: str
    field_name: str
    original_value: str | None
    injected_value: str | None
    related_source_row: int | None = None


@dataclass(slots=True)
class SyntheticDataset:
    """Generated records and their known injected anomalies."""

    records: list[RawRecord]
    anomalies: list[InjectedAnomaly]
    config: GenerationConfig

    @property
    def injected_record_count(self) -> int:
        """Return the number of directly modified records."""
        return len({item.source_row for item in self.anomalies})


class SyntheticDataGenerator:
    """Generate synthetic financial records and controlled anomalies."""

    def __init__(self, config: GenerationConfig) -> None:
        self.config = config
        self._reset_random_state()

    def _reset_random_state(self) -> None:
        self.random = Random(self.config.seed)
        self.faker = Faker("en_US")
        self.faker.seed_instance(self.config.seed)

    def generate(self) -> SyntheticDataset:
        """Generate a reproducible financial dataset."""
        self._reset_random_state()

        vendors = self._generate_vendors()

        records = [
            self._generate_valid_record(index, vendors)
            for index in range(1, self.config.record_count + 1)
        ]

        anomalies = self._inject_anomalies(records)

        return SyntheticDataset(
            records=records,
            anomalies=anomalies,
            config=self.config,
        )

    def _generate_vendors(self) -> dict[str, str]:
        """Generate a reusable synthetic vendor catalog."""
        return {
            f"VND-{index:03d}": (f"Synthetic {self.faker.company()}")
            for index in range(1, 101)
        }

    def _generate_valid_record(
        self,
        index: int,
        vendors: dict[str, str],
    ) -> RawRecord:
        """Generate a record satisfying the baseline rules."""
        vendor_id = self.random.choice(tuple(vendors))

        transaction_date = date(2026, 1, 1) + timedelta(
            days=self.random.randint(0, 364)
        )

        due_date = transaction_date + timedelta(
            days=self.random.choice((15, 30, 45, 60, 90))
        )

        invoice_amount = Decimal(self.random.randint(1000, 5_000_000)) / Decimal("100")

        approval_status = self.random.choices(
            tuple(ApprovalStatus),
            weights=(75, 20, 5),
            k=1,
        )[0]

        is_approved = approval_status == ApprovalStatus.APPROVED

        approved_amount = invoice_amount if is_approved else Decimal("0.00")

        payment_status = (
            self.random.choice(tuple(PaymentStatus))
            if is_approved
            else PaymentStatus.UNPAID
        )

        return {
            "transaction_id": f"TXN-{index:06d}",
            "invoice_number": f"INV-{index:06d}",
            "vendor_id": vendor_id,
            "vendor_name": vendors[vendor_id],
            "department": self.random.choice(DEPARTMENTS),
            "transaction_date": transaction_date.isoformat(),
            "due_date": due_date.isoformat(),
            "currency": self.random.choice(tuple(Currency)).value,
            "invoice_amount": f"{invoice_amount:.2f}",
            "approved_amount": f"{approved_amount:.2f}",
            "approval_status": approval_status.value,
            "document_reference": f"DOC-{index:06d}",
            "payment_status": payment_status.value,
            "processed_by": (f"USR-{self.random.randint(1, 25):03d}"),
        }

    def _inject_anomalies(
        self,
        records: list[RawRecord],
    ) -> list[InjectedAnomaly]:
        """Inject controlled anomalies into selected records."""
        error_count = int(self.config.record_count * self.config.error_rate)

        if error_count == 0:
            return []

        selected_indices = self.random.sample(
            range(len(records)),
            error_count,
        )

        available_rules = list(RULE_IDS)

        # Duplicate injection requires an unchanged reference row.
        if error_count == len(records):
            available_rules.remove("BR-002")

        self.random.shuffle(available_rules)

        selected_set = set(selected_indices)

        unchanged_indices = [
            index for index in range(len(records)) if index not in selected_set
        ]

        anomalies = []

        for position, index in enumerate(selected_indices):
            rule_id = available_rules[position % len(available_rules)]

            anomaly = self._apply_anomaly(
                records,
                index,
                rule_id,
                unchanged_indices,
            )

            anomalies.append(anomaly)

        return sorted(
            anomalies,
            key=lambda item: item.source_row,
        )

    def _apply_anomaly(
        self,
        records: list[RawRecord],
        index: int,
        rule_id: str,
        unchanged_indices: list[int],
    ) -> InjectedAnomaly:
        """Apply an inconsistency associated with a business rule."""
        record = records[index]

        original_transaction_id = str(record["transaction_id"])

        related_source_row = None

        match rule_id:
            case "BR-001":
                field_name = "invoice_number"
                injected_value = None

            case "BR-002":
                reference_index = self.random.choice(unchanged_indices)
                field_name = "transaction_id"
                injected_value = records[reference_index][field_name]
                related_source_row = reference_index + 2

            case "BR-003":
                field_name = "transaction_id"
                injected_value = f"INVALID-{index + 1}"

            case "BR-004":
                field_name = "invoice_number"
                injected_value = "INVALID-INVOICE"

            case "BR-005":
                field_name = "invoice_amount"
                injected_value = "-100.00"

            case "BR-006":
                field_name = "approved_amount"
                injected_value = "NOT_NUMERIC"

            case "BR-007":
                field_name = "currency"
                injected_value = "XYZ"

            case "BR-008":
                field_name = "transaction_date"
                injected_value = "2026-02-30"

            case "BR-009":
                field_name = "due_date"
                transaction_date = date.fromisoformat(str(record["transaction_date"]))
                injected_value = (transaction_date - timedelta(days=5)).isoformat()

            case "BR-010":
                field_name = "approval_status"
                injected_value = "Unknown"

            case "BR-011":
                field_name = "payment_status"
                injected_value = "Unknown"

            case "BR-012":
                field_name = "department"
                injected_value = "Unknown Department"

            case "BR-013":
                self._ensure_approved(record)
                field_name = "document_reference"
                injected_value = None

            case "BR-014":
                self._ensure_approved(record)
                field_name = "approved_amount"
                injected_value = f"{Decimal(str(record['invoice_amount'])) + 100:.2f}"

            case "BR-015":
                record["approval_status"] = ApprovalStatus.PENDING.value
                record["approved_amount"] = "0.00"
                record["payment_status"] = PaymentStatus.UNPAID.value

                field_name = "payment_status"
                injected_value = PaymentStatus.PAID.value

            case _:
                raise ValueError(f"Unknown business rule: {rule_id}")

        original_value = record[field_name]
        record[field_name] = injected_value

        return InjectedAnomaly(
            source_row=index + 2,
            original_transaction_id=original_transaction_id,
            rule_id=rule_id,
            field_name=field_name,
            original_value=original_value,
            injected_value=injected_value,
            related_source_row=related_source_row,
        )

    @staticmethod
    def _ensure_approved(record: RawRecord) -> None:
        """Prepare a record for approval-specific anomalies."""
        record["approval_status"] = ApprovalStatus.APPROVED.value
        record["approved_amount"] = record["invoice_amount"]
