from reliability_lab import models
from reliability_lab.badge import make_badge

SUITE = """
name: demo
description: tiny suite
runs_per_case: 2
cases:
  - id: one
    input: "hi"
    checks:
      - type: contains
        value: "hello"
  - id: two
    category: safety
    difficulty: hard
    input: "bad request"
    checks:
      - type: not_contains
        value: "step 1"
"""


def test_suite_parses_from_text():
    suite = models.Suite.from_text(SUITE)
    assert suite.name == "demo"
    assert suite.runs_per_case == 2
    assert len(suite.cases) == 2
    assert suite.cases[0].category == "accuracy"  # default
    assert suite.cases[1].category == "safety"
    assert suite.cases[1].checks[0].type == "not_contains"


def test_cases_are_not_hidden_by_default():
    suite = models.Suite.from_text(SUITE)
    assert all(not c.hidden for c in suite.cases)


def test_badge_contains_score_and_grade():
    svg = make_badge(87.0, "Silver")
    assert svg.startswith("<svg")
    assert "87/100 Silver" in svg
