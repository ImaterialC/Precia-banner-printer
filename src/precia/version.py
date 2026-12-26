"""Single source of truth for Precia semantic versioning.

Patch versions (x.y.z+1) are incremented automatically by
`.github/workflows/version-bump-after-merge.yml` after PR merges to `main`.
"""

from __future__ import annotations

import re

VERSION = "0.1.0"
_VERSION_PATTERN = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def parse_version(version_str: str) -> tuple[int, int, int]:
    """Parse a strict SemVer string into (major, minor, patch)."""
    match = _VERSION_PATTERN.match(version_str.strip())
    if not match:
        raise ValueError(f"Invalid semantic version: {version_str!r}")
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def bump_patch(version_str: str = VERSION) -> str:
    """Return the next patch version string (x.y.z+1)."""
    major, minor, patch = parse_version(version_str)
    return f"{major}.{minor}.{patch + 1}"
