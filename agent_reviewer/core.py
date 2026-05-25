"""Core types and the engine that runs many reviewers over a set of files.

A "reviewer" is any object with a ``review(path, text) -> list[Finding]`` method.
The engine fans a file out to every registered reviewer and collects their
findings, so adding a new perspective (a linter, a policy check, or an
LLM-backed critic) is just one more class. That fan-out-then-merge shape is the
same one I use for multi-agent review pipelines at work.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Protocol

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


@dataclass(frozen=True)
class Finding:
    reviewer: str
    severity: str          # critical | high | medium | low
    path: str
    line: int
    message: str

    def __post_init__(self) -> None:
        if self.severity not in SEVERITY_ORDER:
            raise ValueError(f"unknown severity: {self.severity!r}")


class Reviewer(Protocol):
    """Anything that can look at a file and return findings."""

    name: str

    def review(self, path: str, text: str) -> list[Finding]: ...


@dataclass
class ReviewReport:
    findings: list[Finding] = field(default_factory=list)

    @property
    def clean(self) -> bool:
        return not self.findings

    def by_severity(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for f in self.findings:
            counts[f.severity] = counts.get(f.severity, 0) + 1
        return counts

    def sorted(self) -> list[Finding]:
        return sorted(self.findings, key=lambda f: (SEVERITY_ORDER[f.severity], f.path, f.line))

    def __str__(self) -> str:
        if self.clean:
            return "Review: clean (0 findings)"
        lines = [f"Review: {len(self.findings)} finding(s) {self.by_severity()}"]
        for f in self.sorted():
            lines.append(f"  [{f.severity:<8}] {f.path}:{f.line} ({f.reviewer}) {f.message}")
        return "\n".join(lines)


class ReviewEngine:
    """Runs every registered reviewer over every file and merges the results."""

    def __init__(self, reviewers: Iterable[Reviewer]):
        self.reviewers = list(reviewers)
        if not self.reviewers:
            raise ValueError("ReviewEngine needs at least one reviewer")

    def review_text(self, path: str, text: str) -> ReviewReport:
        report = ReviewReport()
        for r in self.reviewers:
            report.findings.extend(r.review(path, text))
        return report

    def review_paths(self, paths: Iterable[str | Path], encoding: str = "utf-8") -> ReviewReport:
        report = ReviewReport()
        for p in paths:
            p = Path(p)
            try:
                text = p.read_text(encoding=encoding)
            except (UnicodeDecodeError, OSError):
                continue  # skip binaries / unreadable files
            report.findings.extend(self.review_text(str(p), text).findings)
        return report
