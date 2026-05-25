"""multi-agent-reviewer: run many independent reviewers over your code and merge the findings.

Each reviewer is a small, focused critic (secrets, TODOs, complexity, or your own
LLM-backed one). The engine fans every file out to all of them and aggregates the
result, so adding a new perspective never touches the existing ones.
"""

from .core import Finding, Reviewer, ReviewEngine, ReviewReport
from .reviewers import ComplexityReviewer, SecretReviewer, TodoReviewer, default_reviewers

__version__ = "0.1.0"
__all__ = [
    "Finding", "Reviewer", "ReviewEngine", "ReviewReport",
    "SecretReviewer", "TodoReviewer", "ComplexityReviewer", "default_reviewers",
]
