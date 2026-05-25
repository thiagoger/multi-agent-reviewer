"""Command-line entry point.

    agent-review path/to/code            # review a folder
    agent-review file.py --min high      # only high/critical findings
    agent-review src/ --fail-on critical # exit non-zero if a critical is found (good for CI)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import SEVERITY_ORDER, ReviewEngine
from .reviewers import default_reviewers


def _iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for p in sorted(root.rglob("*")):
        if p.is_file() and ".git" not in p.parts:
            yield p


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-review", description="Multi-agent code reviewer.")
    parser.add_argument("path", help="file or directory to review")
    parser.add_argument("--min", default="low", choices=list(SEVERITY_ORDER),
                        help="minimum severity to report")
    parser.add_argument("--fail-on", default=None, choices=list(SEVERITY_ORDER),
                        help="exit with code 1 if a finding at this severity or worse exists")
    args = parser.parse_args(argv)

    engine = ReviewEngine(default_reviewers())
    report = engine.review_paths(_iter_files(Path(args.path)))

    threshold = SEVERITY_ORDER[args.min]
    report.findings = [f for f in report.findings if SEVERITY_ORDER[f.severity] <= threshold]
    print(report)

    if args.fail_on:
        worst = min((SEVERITY_ORDER[f.severity] for f in report.findings), default=99)
        if worst <= SEVERITY_ORDER[args.fail_on]:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
