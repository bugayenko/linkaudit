"""Command line entry point for the symlink auditor."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from linkaudit.audit import AuditReport, audit


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="linkaudit",
        description="Report broken and absolute symlinks under a root directory.",
    )
    parser.add_argument("root", type=Path, help="directory to scan")
    parser.add_argument("--json", action="store_true", help="emit one JSON object")
    parser.add_argument(
        "--skip-hidden",
        action="store_true",
        help="skip dot directories such as .git and .cache",
    )
    parser.add_argument(
        "--fail-on-broken",
        action="store_true",
        help="exit 1 when at least one broken link is found",
    )
    return parser


def format_text(report: AuditReport) -> str:
    lines = []
    for record in report.links:
        lines.append(f"{record.status:<8} {record.path} -> {record.target}")
    counts = report.summary()
    lines.append(
        "scanned {root}: {ok} ok, {absolute} absolute, {broken} broken".format(
            root=report.root, **counts
        )
    )
    return "\n".join(lines)


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    root = args.root
    if not root.exists():
        print(f"linkaudit: no such directory: {root}", file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f"linkaudit: not a directory: {root}", file=sys.stderr)
        return 2
    report = audit(root, skip_hidden=args.skip_hidden)
    if args.json:
        print(json.dumps(report.as_dict(), indent=2))
    else:
        print(format_text(report))
    if args.fail_on_broken and report.broken():
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
