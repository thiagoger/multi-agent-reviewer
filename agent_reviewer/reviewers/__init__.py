"""Built-in, dependency-free reviewers plus the default set."""

from .complexity import ComplexityReviewer
from .secrets import SecretReviewer
from .todos import TodoReviewer


def default_reviewers():
    """The reviewers used when none are specified: secrets, TODOs, complexity."""
    return [SecretReviewer(), TodoReviewer(), ComplexityReviewer()]


__all__ = ["SecretReviewer", "TodoReviewer", "ComplexityReviewer", "default_reviewers"]
