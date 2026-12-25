"""Shared helpers for the Q2.1 analyses (Card Q2.1): snapshot loading, ordinal scales, rating signatures.

The independent calculator (`../calculator`) is used unchanged for every calculation.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import calculator  # noqa: E402  (package in data/evaluation/calculator)

LIKELIHOOD = ["Very Unlikely", "Unlikely", "Possible", "Likely", "Very Likely"]
RISK = ["Minor", "Moderate", "Significant", "Major"]
STATES = ["Dissatisfied", "Unknown", "Satisfied"]
RANK = {"likelihood": {n: i for i, n in enumerate(LIKELIHOOD)}, "risk": {n: i for i, n in enumerate(RISK)}}


def load(snapshot_dir: Path):
    return calculator.load_snapshot(snapshot_dir / "risk_export.jsonld", snapshot_dir / "rule_export.jsonld")


def consequence(impact_id: str, scenario_id: str) -> str:
    """Impact identifier without the scenario suffix (consequence, Amendment 3)."""
    suffix = "_" + scenario_id.split(":", 1)[1]
    name = impact_id.split(":", 1)[1]
    return name[: -len(suffix)] if name.endswith(suffix) else name


def scenario_signature(snapshot, scenario_id: str) -> tuple:
    """Likelihood per technique and risk level per (technique, consequence) for one scenario's profile."""
    result = calculator.ratings({"scenario": scenario_id}, snapshot)
    signature = []
    for row in result["techniques"]:
        signature.append((row["technique"], "likelihood", "", row["likelihood"]))
        for risk in row["risks"]:
            signature.append((row["technique"], "risk", consequence(risk["impact"], scenario_id), risk["risk_level"]))
    return tuple(sorted(signature))


def category_of(assumption: str) -> str:
    return assumption.split("-")[0]


def snapshot_dir_default() -> Path:
    return Path(__file__).resolve().parents[1] / "calculator_spec" / "package" / "snapshot"
