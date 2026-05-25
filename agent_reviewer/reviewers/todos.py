"""Flags leftover TODO / FIXME / HACK / XXX markers."""

from __future__ import annotations

import re

from ..core import Finding

_MARKER = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b[:\s-]*(.*)", re.IGNORECASE)
_SEVERITY = {"todo": "low", "xxx": "low", "hack": "medium", "fixme": "medium"}


class TodoReviewer:
    name = "todos"

    def review(self, path: str, text: str) -> list[Finding]:
        out: list[Finding] = []
        for lineno, line in enumerate(text.splitlines(), start=1):
            m = _MARKER.search(line)
            if m:
                marker = m.group(1).lower()
                note = m.group(2).strip()
                msg = f"{marker.upper()} left in code" + (f": {note[:60]}" if note else "")
                out.append(Finding(
                    reviewer=self.name, severity=_SEVERITY.get(marker, "low"),
                    path=path, line=lineno, message=msg,
                ))
        return out
