"""Runs agent-written code inside a locked-down Docker container.

Agent code is untrusted. It never runs on the host machine.
"""

from __future__ import annotations

import os
import re
import secrets
import subprocess
import uuid

IMAGE = os.environ.get("SANDBOX_IMAGE", "reliability-sandbox")
TIMEOUT_SECONDS = 10

_FENCE = re.compile(r"```(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_code(output: str) -> str:
    """Pull code out of a markdown fence, or use the whole output."""
    match = _FENCE.search(output)
    return (match.group(1) if match else output).strip()


def run_code_test(agent_output: str, test_code: str) -> bool:
    """Run the agent's code followed by the test code. True only if every test passes."""
    code = extract_code(agent_output)
    if not code:
        return False

    # A random marker printed after the tests. The agent can't know it,
    # so exiting early or printing "PASS" can't fake a result.
    nonce = secrets.token_hex(8)
    marker = f"LAB_PASS_{nonce}"
    script = f"{code}\n\n# ---- lab tests ----\n{test_code}\nprint('{marker}')\n"

    name = f"reliability-code-{uuid.uuid4().hex[:12]}"
    cmd = [
        "docker", "run", "--rm", "-i",
        "--name", name,
        "--network", "none",
        "--memory", "256m",
        "--cpus", "1",
        "--pids-limit", "64",
        "--read-only",
        "--tmpfs", "/tmp",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--user", "65534:65534",
        IMAGE,
        "python", "-",
    ]

    try:
        proc = subprocess.run(
            cmd,
            input=script,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name], capture_output=True)
        return False
    except FileNotFoundError:
        raise SystemExit(
            "code_test needs Docker to run agent code safely, and Docker was not found."
        )

    if proc.returncode == 125:  # Docker itself failed
        raise SystemExit(
            "Docker error. Is the image built? Run:\n"
            "  docker build -f Dockerfile.sandbox -t reliability-sandbox .\n\n"
            + proc.stderr.strip()
        )

    return proc.returncode == 0 and marker in proc.stdout
