"""Validated configuration models for business rules."""

import re
from dataclasses import fields

from pydantic import BaseModel, ConfigDict, field_validator

from enterprise_automation.domain.enums import Severity
from enterprise_automation.domain.models import FinancialRecord

RULE_IDS = frozenset(f"BR-{number:03d}" for number in range(1, 16))


class RuleSettings(BaseModel):
    """Configuration for an individual business rule."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool = True
    severity: Severity


class ValidationSettings(BaseModel):
    """Business validation parameters."""

    model_config = ConfigDict(extra="forbid")

    required_fields: list[str]
    transaction_id_pattern: str
    invoice_number_pattern: str

    allowed_currencies: list[str]
    allowed_approval_statuses: list[str]
    allowed_payment_statuses: list[str]
    allowed_departments: list[str]

    @field_validator("required_fields")
    @classmethod
    def validate_required_fields(cls, values):
        valid_fields = {item.name for item in fields(FinancialRecord)}

        if not set(values).issubset(valid_fields):
            raise ValueError("Unknown required financial field.")

        return values

    @field_validator(
        "transaction_id_pattern",
        "invoice_number_pattern",
    )
    @classmethod
    def validate_patterns(cls, value):
        try:
            re.compile(value)
        except re.error as error:
            raise ValueError("Invalid regular expression.") from error

        return value

    @field_validator(
        "allowed_currencies",
        "allowed_approval_statuses",
        "allowed_payment_statuses",
        "allowed_departments",
    )
    @classmethod
    def validate_allowed_values(cls, values):
        if not values or any(not value.strip() for value in values):
            raise ValueError("Allowed values cannot be empty.")

        return values


class EngineSettings(BaseModel):
    """Complete validation engine configuration."""

    model_config = ConfigDict(extra="forbid")

    version: int
    validation: ValidationSettings
    rules: dict[str, RuleSettings]

    @field_validator("version")
    @classmethod
    def validate_version(cls, value):
        if value != 1:
            raise ValueError("Unsupported configuration version.")

        return value

    @field_validator("rules")
    @classmethod
    def validate_rule_ids(cls, values):
        if set(values) != RULE_IDS:
            raise ValueError("Configuration must define BR-001 through BR-015.")

        return values
