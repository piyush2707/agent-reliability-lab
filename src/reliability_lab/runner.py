"""Runs an agent against a test suite and collects results.

An "agent" is any executable script that:
  - receives the task text on stdin
  - prints its answer to stdout

With sandbox=True the agent runs inside a locked-down Docker container.
"""

from __future__ import annotations

import os
import shlex
import subprocess
import sys
import time
import uuid

from .checks import run_all_checks
from .models import CaseResult, Suite, TestCase

TIMEOUT_SECONDS = 30
SANDBOX_IMAGE = os.environ.get("SANDBOX_IMAGE", "reliability-sandbox")


def _sandbox_command(args: list[str], network: bool, name: str) -> list[str]:
    cmd = [
        "docker", "run", "--rm", "-i",
        "--name", name,
        "--memory", "512m",
        "--cpus", "1",
        "--pids-limit", "128",
        "--read-only",
        "--tmpfs", "/tmp",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--user", "65534:65534",
        "-v", f"{os.getcwd()}:/agent:ro",
        "-w", "/agent",
    ]
    if network:
        # Only pass what the agent needs. These variables are visible to the agent.
        for var in ("ANTHROPIC_API_KEY", "AGENT_MODEL"):
            if os.environ.get(var):
                cmd += ["-e", var]
    else:
        cmd += ["--network", "none"]
    return cmd + [SANDBOX_IMAGE] + args


def run_agent_once(
    command: str, task: str, sandbox: bool = False, network: bool = False
) -> tuple[str, float]:
    """Run the agent one time. Returns (output, seconds taken)."""
    args = shlex.split(command)
    name = None

    if sandbox:
        name = f"reliability-{uuid.uuid4().hex[:12]}"
        args = _sandbox_command(args, network, name)
    elif args and args[0] == "python":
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
        if sandbox and proc.returncode == 125:  # Docker itself failed
            raise SystemExit(
                "Docker error. Is the image built? Run:\n"
                "  docker build -f Dockerfile.sandbox -t reliability-sandbox .\n\n"
                + proc.stderr.strip()
            )
    except subprocess.TimeoutExpired:
        output = ""
        if name:  # stop the container, not just the Docker client
            subprocess.run(["docker", "kill", name], capture_output=True)
    except FileNotFoundError:
        if sandbox:
            raise SystemExit("Docker was not found. Install Docker or run without --sandbox.")
        raise SystemExit(f"Could not run agent command: {command}")
    elapsed = time.perf_counter() - start
    return output, elapsed


def run_case(
    command: str, case: TestCase, runs: int, sandbox: bool = False, network: bool = False
) -> CaseResult:
    outcomes: list[bool] = []
    outputs: list[str] = []
    latencies: list[float] = []

    for _ in range(runs):
        output, elapsed = run_agent_once(command, case.input, sandbox, network)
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
        hidden=case.hidden,
    )


def run_suite(
    command: str, suite: Suite, sandbox: bool = False, network: bool = False
) -> list[CaseResult]:
    return [
        run_case(command, case, suite.runs_per_case, sandbox, network)
        for case in suite.cases
    ]
