"""Flags overly long functions, a cheap proxy for code that needs refactoring.

Works on Python source via the ``ast`` module. Non-Python files are skipped,
which keeps the reviewer honest instead of guessing.
"""

from __future__ import annotations

import ast

from ..core import Finding

MAX_FUNCTION_LINES = 60


class ComplexityReviewer:
    name = "complexity"

    def __init__(self, max_function_lines: int = MAX_FUNCTION_LINES):
        self.max_function_lines = max_function_lines

    def review(self, path: str, text: str) -> list[Finding]:
        if not path.endswith(".py"):
            return []
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return []

        out: list[Finding] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                end = getattr(node, "end_lineno", node.lineno)
                length = end - node.lineno + 1
                if length > self.max_function_lines:
                    out.append(Finding(
                        reviewer=self.name, severity="medium", path=path, line=node.lineno,
                        message=f"function '{node.name}' is {length} lines "
                                f"(> {self.max_function_lines}); consider splitting",
                    ))
        return out
