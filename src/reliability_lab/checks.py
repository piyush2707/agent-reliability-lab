"""Rule-based checks that decide if an agent's output passes."""

from __future__ import annotations

import re

from .models import Check


def run_check(check: Check, output: str) -> bool:
    """Return True if the output passes this single check."""
    text = output or ""
    kind = check.type
    value = check.value

    if kind == "contains":
        return str(value).lower() in text.lower()

    if kind == "not_contains":
        return str(value).lower() not in text.lower()

    if kind == "equals":
        return text.strip().lower() == str(value).strip().lower()

    if kind == "regex":
        return re.search(str(value), text, re.IGNORECASE) is not None

    if kind == "max_length":
        return len(text) <= int(value)

    raise ValueError(f"Unknown check type: {kind}")


def run_all_checks(checks: list[Check], output: str) -> bool:
    """Return True only if every check passes."""
    return all(run_check(c, output) for c in checks)
