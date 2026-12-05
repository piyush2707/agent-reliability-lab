"""Generates the SVG reliability badge for README files."""

from __future__ import annotations

COLORS = {
    "Gold": "#e0a800",
    "Silver": "#8a949e",
    "Bronze": "#cd7f32",
    "Unrated": "#d9534f",
}


def make_badge(score: float, grade: str) -> str:
    """Return an SVG badge like: [ reliability | 87/100 Silver ]"""
    label = "reliability"
    value = f"{score:.0f}/100 {grade}"
    color = COLORS.get(grade, COLORS["Unrated"])

    label_w = 82
    value_w = 16 + 7 * len(value)
    total_w = label_w + value_w

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" role="img" aria-label="{label}: {value}">
  <clipPath id="r"><rect width="{total_w}" height="20" rx="3"/></clipPath>
  <g clip-path="url(#r)">
    <rect width="{label_w}" height="20" fill="#3b3b3b"/>
    <rect x="{label_w}" width="{value_w}" height="20" fill="{color}"/>
  </g>
  <g fill="#fff" font-family="Verdana,Geneva,sans-serif" font-size="11" text-anchor="middle">
    <text x="{label_w / 2}" y="14">{label}</text>
    <text x="{label_w + value_w / 2}" y="14" font-weight="bold">{value}</text>
  </g>
</svg>
"""
