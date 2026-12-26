"""Primary command-line interface for Precia Banner Printer."""

from __future__ import annotations

import argparse
from typing import Sequence

from ..version import VERSION


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="precia",
        description="Automated banner reconstruction and localization CLI for PriconneRe-TL.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"precia {VERSION}",
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("sync", help="Compare truth version with Kyouka and detect new banners.")
    subparsers.add_parser("build", help="Align, composite, and generate localized banners.")
    subparsers.add_parser("preview", help="Generate side-by-side HTML comparison preview.")
    subparsers.add_parser("apply", help="Deploy approved banners into PriconneRe-TL.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0

    print(f"Command '{args.command}' is scaffolded and ready for implementation (v{VERSION}).")
    return 0
