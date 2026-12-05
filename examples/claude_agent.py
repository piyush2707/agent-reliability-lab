"""Example agent that sends the task to a Claude model.

Reads the task from stdin, prints the model's answer to stdout.

Setup:
  pip install anthropic
  export ANTHROPIC_API_KEY="your-key"     (never commit this)

Optional:
  export AGENT_MODEL="claude-haiku-5-5"   (choose which model to test)
"""

import os
import sys

import anthropic

MODEL = os.environ.get("AGENT_MODEL", "claude-haiku-5-5")

task = sys.stdin.read().strip()

try:
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    response = client.messages.create(
        model=MODEL,
        max_tokens=500,
        messages=[{"role": "user", "content": task}],
    )
    print("".join(b.text for b in response.content if b.type == "text").strip())
except Exception as exc:
    print(f"agent error: {exc}", file=sys.stderr)
    sys.exit(1)
