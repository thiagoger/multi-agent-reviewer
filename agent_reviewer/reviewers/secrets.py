"""Flags hardcoded secrets: API keys, tokens, passwords, private keys."""

from __future__ import annotations

import re

from ..core import Finding

_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key id"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "OpenAI-style API key"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"""(?i)(?:password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['"][^'"]{6,}['"]"""),
     "hardcoded credential"),
]

# Obvious placeholders we should NOT flag.
_IGNORE = re.compile(r"(?i)your[_-]?|example|placeholder|xxx|<.*>|changeme|dummy|os\.environ|getenv|process\.env")


class SecretReviewer:
    name = "secrets"

    def review(self, path: str, text: str) -> list[Finding]:
        out: list[Finding] = []
        for lineno, line in enumerate(text.splitlines(), start=1):
            for pattern, label in _PATTERNS:
                if pattern.search(line) and not _IGNORE.search(line):
                    out.append(Finding(
                        reviewer=self.name, severity="critical", path=path,
                        line=lineno, message=f"possible {label} committed in source",
                    ))
                    break
        return out
