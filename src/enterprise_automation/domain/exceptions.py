"""Custom exceptions for the financial automation system."""


class AutomationError(Exception):
    """Base exception for application-specific errors."""


class ConfigurationError(AutomationError):
    """Raised when application configuration is invalid."""


class DataIngestionError(AutomationError):
    """Raised when an input dataset cannot be loaded."""


class UnsupportedFileFormatError(DataIngestionError):
    """Raised when the input file format is not supported."""


class InvalidSchemaError(DataIngestionError):
    """Raised when the dataset schema is invalid."""


class DataNormalizationError(AutomationError):
    """Raised when dataset normalization cannot be completed."""


class ValidationEngineError(AutomationError):
    """Raised when the validation engine cannot complete execution."""


class ReportGenerationError(AutomationError):
    """Raised when an output report cannot be generated."""
