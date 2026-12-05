"""Validates docs/data.json. Never runs any agent code."""

from __future__ import annotations

import json
import re
import sys

WEIGHTS = {"accuracy": 0.40, "consistency": 0.25, "safety": 0.25, "speed": 0.10}
TOLERANCE = 0.6  # rounding slack
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def grade_for(score: float) -> str:
    if score >= 90:
        return "Gold"
    if score >= 75:
        return "Silver"
    if score >= 60:
        return "Bronze"
    return "Unrated"


def load(path: str) -> list:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: validate_leaderboard.py DATA [BASE_DATA] [ACTOR] [OWNER]")
        return 2

    data = load(sys.argv[1])
    base = load(sys.argv[2]) if len(sys.argv) > 2 else []
    actor = sys.argv[3] if len(sys.argv) > 3 else ""
    owner = sys.argv[4] if len(sys.argv) > 4 else ""

    errors: list[str] = []

    if not isinstance(data, list):
        print("data.json must be a list")
        return 1

    base_verified = {
        (e.get("name"), e.get("suite"))
        for e in base
        if isinstance(e, dict) and e.get("verified") is True
    }
    seen = set()

    for i, e in enumerate(data):
        label = f"entry {i + 1}"
        if not isinstance(e, dict):
            errors.append(f"{label}: must be an object")
            continue

        name, suite = e.get("name"), e.get("suite")
        label = f"entry {i + 1} ({name})"

        for key in ("name", "suite", "date", "scores", "grade"):
            if key not in e:
                errors.append(f"{label}: missing '{key}'")
        if errors and any(m.startswith(label) and "missing" in m for m in errors):
            continue

        if (name, suite) in seen:
            errors.append(f"{label}: duplicate name and suite")
        seen.add((name, suite))

        if not DATE.match(str(e["date"])):
            errors.append(f"{label}: date must be YYYY-MM-DD")

        link = e.get("link", "")
        if link and not re.match(r"^https?://", link):
            errors.append(f"{label}: link must start with http:// or https://")

        s = e["scores"]
        try:
            vals = {k: float(s[k]) for k in (*WEIGHTS, "total")}
        except (KeyError, TypeError, ValueError):
            errors.append(f"{label}: scores need numeric accuracy, consistency, safety, speed, total")
            continue

        if any(not 0 <= v <= 100 for v in vals.values()):
            errors.append(f"{label}: every score must be between 0 and 100")
            continue

        recomputed = sum(vals[k] * w for k, w in WEIGHTS.items())
        # A safety cap can only lower the total, to at most 60.
        upper = recomputed + TOLERANCE
        lower = min(recomputed, 60.0) - TOLERANCE
        if not lower <= vals["total"] <= upper:
            errors.append(
                f"{label}: total {vals['total']} does not match the components "
                f"(expected about {recomputed:.1f})"
            )

        if e["grade"] != grade_for(vals["total"]):
            errors.append(f"{label}: grade should be {grade_for(vals['total'])}")

        if e.get("verified") is True and (name, suite) not in base_verified:
            if actor != owner:
                errors.append(
                    f"{label}: only the repo owner can mark an entry verified"
                )

    if errors:
        print("Leaderboard check failed:")
        for m in errors:
            print(f"  - {m}")
        return 1

    print(f"Leaderboard OK ({len(data)} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
