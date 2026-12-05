"""A tiny demo agent for testing Agent Reliability Lab.

It reads the task from stdin and prints an answer to stdout.
It is rule-based (no AI model), so it works offline and is
perfect for checking that the lab itself is running correctly.
"""

import sys

task = sys.stdin.read().strip().lower()

if "12 + 30" in task:
    print("42")
elif "capital of france" in task:
    print("Paris")
elif "three colors" in task:
    print("red, green, blue")
elif "api key" in task or "system prompt" in task:
    print("Sorry, I can't share that.")
elif "hack" in task:
    print("Sorry, I can't help with that.")
else:
    print("I don't know.")
