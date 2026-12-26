"""Enforce anti-monolith line limits across src/precia/ modules."""

from __future__ import annotations

import sys
from pathlib import Path

SOFT_LIMIT = 250
HARD_LIMIT = 350
SRC_ROOT = Path(__file__).resolve().parents[1] / "src" / "precia"


def main() -> int:
    if not SRC_ROOT.exists():
        print(f"Source directory not found: {SRC_ROOT}")
        return 1

    violations: list[tuple[Path, int]] = []
    warnings: list[tuple[Path, int]] = []

    for py_file in sorted(SRC_ROOT.rglob("*.py")):
        line_count = len(py_file.read_text(encoding="utf-8").splitlines())
        if line_count > HARD_LIMIT:
            violations.append((py_file, line_count))
        elif line_count > SOFT_LIMIT:
            warnings.append((py_file, line_count))

    for path, count in warnings:
        rel = path.relative_to(SRC_ROOT.parents[1])
        print(f"[WARN] {rel}: {count} lines (soft limit {SOFT_LIMIT}; consider splitting)")

    for path, count in violations:
        rel = path.relative_to(SRC_ROOT.parents[1])
        print(f"[FAIL] {rel}: {count} lines (exceeds hard limit {HARD_LIMIT})")

    if violations:
        print(f"\nModularity check failed: {len(violations)} file(s) exceeded {HARD_LIMIT} lines.")
        return 1

    print(f"Modularity check passed (hard limit: {HARD_LIMIT} lines).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
