"""Smoke tests for the project development environment."""

import sys
from importlib.metadata import version

import pytest

import enterprise_automation


@pytest.mark.unit
def test_python_version() -> None:
    """Verify that the project runs with Python 3.15."""
    assert sys.version_info[:2] == (3, 15)


@pytest.mark.unit
def test_package_import() -> None:
    """Verify that the application package is importable."""
    assert enterprise_automation.__version__


@pytest.mark.unit
def test_package_metadata_version() -> None:
    """Verify that package metadata matches the source version."""
    assert (
        version("enterprise-workflow-automation") == enterprise_automation.__version__
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    "package_name",
    [
        "pandas",
        "openpyxl",
        "PyYAML",
        "pydantic",
        "faker",
        "pytest",
        "pytest-cov",
        "ruff",
    ],
)
def test_required_dependencies(package_name: str) -> None:
    """Verify that required dependencies are installed."""
    assert version(package_name)
