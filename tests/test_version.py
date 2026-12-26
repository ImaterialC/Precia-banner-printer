"""Unit tests for Precia versioning helpers."""

import pytest

from precia.version import VERSION, bump_patch, parse_version


def test_version_is_valid_semver() -> None:
    major, minor, patch = parse_version(VERSION)
    assert major >= 0 and minor >= 0 and patch >= 0


def test_bump_patch_increments_z() -> None:
    assert bump_patch("0.1.0") == "0.1.1"
    assert bump_patch("1.4.9") == "1.4.10"


def test_parse_version_rejects_invalid() -> None:
    with pytest.raises(ValueError):
        parse_version("v0.1.0")
