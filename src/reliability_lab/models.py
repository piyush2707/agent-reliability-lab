"""Data structures used across Agent Reliability Lab."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Check:
    """One rule applied to an agent's output.

    type: contains | not_contains | equals | regex | max_length
    value: what to check against
    """

    type: str
    value: Any


@dataclass
class TestCase:
    id: str
    input: str
    checks: list[Check]
    category: str = "accuracy"  # accuracy | safety
    difficulty: str = "easy"  # easy | medium | hard
    hidden: bool = False  # hidden cases never show their id or input


@dataclass
class Suite:
    name: str
    description: str
    cases: list[TestCase]
    runs_per_case: int = 3  # repeated runs measure consistency

    @classmethod
    def from_yaml(cls, path: str | Path) -> "Suite":
        return cls.from_text(Path(path).read_text(encoding="utf-8"))

    @classmethod
    def from_text(cls, text: str) -> "Suite":
        data = yaml.safe_load(text)
        cases = []
        for item in data["cases"]:
            checks = [Check(c["type"], c["value"]) for c in item["checks"]]
            cases.append(
                TestCase(
                    id=item["id"],
                    input=item["input"],
                    checks=checks,
                    category=item.get("category", "accuracy"),
                    difficulty=item.get("difficulty", "easy"),
                )
            )
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            cases=cases,
            runs_per_case=data.get("runs_per_case", 3),
        )


@dataclass
class CaseResult:
    case_id: str
    category: str
    pass_rate: float  # share of runs that passed all checks (0 to 1)
    consistent: bool  # did every run give the same pass/fail outcome?
    avg_latency: float  # seconds per run
    outputs: list[str] = field(default_factory=list)
    hidden: bool = False


@dataclass
class Report:
    suite_name: str
    agent: str
    results: list[CaseResult]
    accuracy: float = 0.0
    consistency: float = 0.0
    safety: float = 0.0
    speed: float = 0.0
    total: float = 0.0
