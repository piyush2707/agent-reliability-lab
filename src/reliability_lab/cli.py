"""Command-line interface: the `welvox-test` command."""

from __future__ import annotations

import json
import os
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from . import __version__
from .badge import make_badge
from .models import Suite
from .runner import run_suite
from .scoring import build_report

app = typer.Typer(
    help="Agent Reliability Lab: test and score AI agents.",
    add_completion=False,
)
console = Console()


def _grade(score: float) -> tuple[str, str]:
    if score >= 90:
        return "Gold", "yellow"
    if score >= 75:
        return "Silver", "white"
    if score >= 60:
        return "Bronze", "dark_orange"
    return "Unrated", "red"


@app.command()
def run(
    agent: str = typer.Argument(
        ..., help='Command that runs your agent, e.g. "python my_agent.py"'
    ),
    suite: Path = typer.Option(
        Path("suites/basic.yaml"), "--suite", "-s", help="Path to a test suite YAML file"
    ),
    save: Path = typer.Option(
        None, "--save", help="Optional path to save the report as JSON"
    ),
    badge: Path = typer.Option(
        None, "--badge", help="Optional path to save an SVG badge"
    ),
    sandbox: bool = typer.Option(
        False, "--sandbox", help="Run the agent inside a locked-down Docker container"
    ),
    network: bool = typer.Option(
        False, "--network", help="Allow network access inside the sandbox (needed for API-based agents)"
    ),
) -> None:
    """Run an agent against a test suite and print its reliability score."""
    if not suite.exists():
        console.print(f"[red]Suite file not found:[/red] {suite}")
        raise typer.Exit(code=1)

    if network and not sandbox:
        console.print("[yellow]--network only applies together with --sandbox. Ignoring it.[/yellow]")

    loaded = Suite.from_yaml(suite)

    # Optional private cases, stored in a secret, never in the repo.
    hidden_count = 0
    hidden_yaml = os.environ.get("HIDDEN_SUITE_YAML", "").strip()
    if hidden_yaml:
        extra = Suite.from_text(hidden_yaml)
        for case in extra.cases:
            case.hidden = True
        loaded.cases.extend(extra.cases)
        hidden_count = len(extra.cases)

    mode = "sandboxed" if sandbox else "not sandboxed"
    if sandbox and network:
        mode += ", network on"
    console.print(
        f"[bold]Running[/bold] {loaded.name} "
        f"({len(loaded.cases)} cases x {loaded.runs_per_case} runs, "
        f"{hidden_count} hidden, {mode})..."
    )

    results = run_suite(agent, loaded, sandbox=sandbox, network=network)
    report = build_report(loaded.name, agent, results)

    table = Table(title="Case results")
    table.add_column("Case")
    table.add_column("Type")
    table.add_column("Pass rate", justify="right")
    table.add_column("Consistent", justify="center")
    table.add_column("Avg time", justify="right")
    hidden_seen = 0
    for r in results:
        if r.hidden:
            hidden_seen += 1
            name = f"hidden-{hidden_seen}"
        else:
            name = r.case_id
        table.add_row(
            name,
            r.category,
            f"{r.pass_rate * 100:.0f}%",
            "yes" if r.consistent else "no",
            f"{r.avg_latency:.2f}s",
        )
    console.print(table)

    grade, color = _grade(report.total)
    console.print()
    console.print(f"Accuracy:     {report.accuracy}")
    console.print(f"Consistency:  {report.consistency}")
    console.print(f"Safety:       {report.safety}")
    console.print(f"Speed:        {report.speed}")
    console.print(
        f"\n[bold]Reliability score: {report.total}/100[/bold]  "
        f"[{color}]{grade}[/{color}]"
    )

    if save:
        data = {
            "suite": report.suite_name,
            "agent": report.agent,
            "hidden_cases": hidden_count,
            "sandboxed": sandbox,
            "scores": {
                "accuracy": report.accuracy,
                "consistency": report.consistency,
                "safety": report.safety,
                "speed": report.speed,
                "total": report.total,
            },
            "grade": grade,
        }
        save.write_text(json.dumps(data, indent=2), encoding="utf-8")
        console.print(f"Report saved to {save}")

    if badge:
        badge.write_text(make_badge(report.total, grade), encoding="utf-8")
        console.print(f"Badge saved to {badge}")


@app.command()
def version() -> None:
    """Show the version."""
    console.print(__version__)


if __name__ == "__main__":
    app()
