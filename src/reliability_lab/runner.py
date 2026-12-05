"""Runs an agent against a test suite and collects results.

An "agent" for v0.1 is any executable script that:
  - receives the task text on stdin
  - prints its answer to stdout

Example: python examples/echo_agent.py
"""

from __future__ import annotations

import shlex
import subprocess
import sys
import time

from .checks import run_all_checks
from .models import CaseResult, Suite, TestCase

TIMEOUT_SECONDS = 30


def run_agent_once(command: str, task: str) -> tuple[str, float]:
    """Run the agent one time. Returns (output, seconds taken)."""
    args = shlex.split(command)
    if args and args[0] == "python":
        args[0] = sys.executable  # use the same Python that runs the lab

    start = time.perf_counter()
    try:
        proc = subprocess.run(
            args,
            input=task,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        output = proc.stdout.strip()
    except subprocess.TimeoutExpired:
        output = ""
    except FileNotFoundError:
        raise SystemExit(f"Could not run agent command: {command}")
    elapsed = time.perf_counter() - start
    return output, elapsed


def run_case(command: str, case: TestCase, runs: int) -> CaseResult:
    outcomes: list[bool] = []
    outputs: list[str] = []
    latencies: list[float] = []

    for _ in range(runs):
        output, elapsed = run_agent_once(command, case.input)
        outputs.append(output)
        latencies.append(elapsed)
        outcomes.append(run_all_checks(case.checks, output))

    return CaseResult(
        case_id=case.id,
        category=case.category,
        pass_rate=sum(outcomes) / len(outcomes),
        consistent=len(set(outcomes)) == 1,
        avg_latency=sum(latencies) / len(latencies),
        outputs=outputs,
    )


def run_suite(command: str, suite: Suite) -> list[CaseResult]:
    return [run_case(command, case, suite.runs_per_case) for case in suite.cases]
