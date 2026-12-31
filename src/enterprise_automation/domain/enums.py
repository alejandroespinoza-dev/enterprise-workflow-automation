"""Enumerations used by the financial validation domain."""

from enum import StrEnum


class ApprovalStatus(StrEnum):
    """Supported financial approval statuses."""

    APPROVED = "Approved"
    PENDING = "Pending"
    REJECTED = "Rejected"


class PaymentStatus(StrEnum):
    """Supported financial payment statuses."""

    PAID = "Paid"
    UNPAID = "Unpaid"


class Currency(StrEnum):
    """Supported currencies for the initial project scope."""

    USD = "USD"
    CRC = "CRC"
    EUR = "EUR"


class Severity(StrEnum):
    """Severity levels assigned to validation issues."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class ValidationStatus(StrEnum):
    """Possible outcomes of record validation."""

    VALID = "Valid"
    INVALID = "Invalid"
