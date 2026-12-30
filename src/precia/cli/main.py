"""Command-line interface for local banner generation and review."""

import argparse
from pathlib import Path
import sys
from typing import Sequence

from ..version import VERSION

KIND_CHOICES = ("prize-gacha", "prize-home", "pickup-home")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="precia", description="Local gacha banner workflow.")
    parser.add_argument("--version", action="version", version=f"precia {VERSION}")
    commands = parser.add_subparsers(dest="command")

    build_cmd = commands.add_parser("build", help="Create the English PNG and standalone preview.")
    build_cmd.add_argument(
        "--kind",
        choices=KIND_CHOICES,
        default="prize-gacha",
        help="Banner family to build (default: prize-gacha).",
    )
    build_cmd.add_argument("--title-side", choices=("left", "right"), help="Override automatic placement.")
    build_cmd.add_argument("--banner", type=Path, help="Input JP banner PNG (supported with --kind prize-home).")

    preview_cmd = commands.add_parser("preview", help="Open the last comparison in your browser.")
    preview_cmd.add_argument(
        "--kind",
        choices=KIND_CHOICES,
        default="prize-gacha",
        help="Banner family preview to open (default: prize-gacha).",
    )

    apply_cmd = commands.add_parser("apply", help="Confirm visual review and install the approved PNG.")
    apply_cmd.add_argument(
        "--kind",
        choices=KIND_CHOICES,
        default="prize-gacha",
        help="Banner family candidate to install (default: prize-gacha).",
    )
    for command in (build_cmd, preview_cmd, apply_cmd):
        command.add_argument("--id", choices=("10425", "10427"),
                             help="Select one Home Pickup banner (default: both).")
    return parser


def apply_reviewed(kind: str, banner_id: str | None = None) -> int:
    from ..build import BANNER, ROOT, stage_paths
    from ..integrations.retl_deployer import destination, install, reviewed_files

    output_dir, preview, record = stage_paths(kind, banner_id)
    fallback = BANNER.name if kind == "prize-gacha" else None
    candidate = reviewed_files(output_dir, preview, record, fallback_name=fallback)
    if kind == "pickup-home":
        from ..pickup import PICKUPS

        if candidate.filename != PICKUPS[banner_id].filename:
            raise ValueError("This review belongs to another banner. Build again.")
    target = destination(ROOT, candidate.filename, kind)
    print(f"Preview: {preview}\nDestination: {target}")
    if target.exists():
        if target.read_bytes() == candidate.data:
            print("The same PNG is already installed.")
            return 0
        raise ValueError("A different file already exists at the destination. No file replaced.")
    if candidate.warning:
        print(f"Warning: {candidate.warning}")
    if not sys.stdin.isatty():
        raise ValueError("Approval requires an interactive terminal.")
    response = input("After visual review, type APPLY to install, or press Enter to cancel: ")
    if response.strip() != "APPLY":
        print("Cancelled. No texture installed.")
        return 0
    recheck = reviewed_files(output_dir, preview, record, fallback_name=fallback)
    if recheck.filename != candidate.filename or recheck.data != candidate.data:
        raise ValueError("The candidate changed during review. Please review again.")
    install(target, candidate.data)
    print(f"Installed: {target}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    try:
        import webbrowser

        from ..build import build, stage_paths

        if args.id and args.kind != "pickup-home":
            raise ValueError("--id requires --kind pickup-home.")
        ids = [args.id]
        if args.kind == "pickup-home" and not args.id:
            from ..pickup import PICKUPS

            ids = list(PICKUPS)
        for banner_id in ids:
            if args.command == "build":
                artifacts = build(args.kind, args.title_side, args.banner, banner_id)
                print(f"Generated: {artifacts.png}\nPreview: {artifacts.preview}\n{artifacts.summary}")
                if artifacts.warning:
                    print(f"Warning: {artifacts.warning}")
            elif args.command == "preview":
                _, preview, _ = stage_paths(args.kind, banner_id)
                if not preview.is_file():
                    raise ValueError(f"Run precia build --kind {args.kind} first.")
                print(f"Preview: {preview}")
                if not webbrowser.open(preview.as_uri()):
                    raise ValueError("Open the preview file in a browser to review it.")
            else:
                apply_reviewed(args.kind, banner_id)
        return 0
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.", file=sys.stderr)
        return 130
    except (OSError, ValueError, KeyError, ImportError) as exc:
        print(f"Precia: {exc}", file=sys.stderr)
        return 1
