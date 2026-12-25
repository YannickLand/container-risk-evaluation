"""Deterministic profile generators for Q2.1 (seed prefix `q21-v1`)."""

from __future__ import annotations

import itertools
import random

from common import STATES

PREFIX = "q21-v1"
ASSUMPTIONS_ORDER = None


def posture_profile(assumptions: list[str], categories: list[str], posture: tuple[str, ...]) -> dict[str, str]:
    by_category = dict(zip(categories, posture))
    return {a: by_category[a.split("-")[0]] for a in assumptions}


def noisy_profile(base: dict[str, str], assumptions: list[str], source: str, k: int, draw: int) -> dict[str, str]:
    """Scenario profile with k distinct assumption states flipped to a different state (seeded)."""
    rng = random.Random(f"{PREFIX}:noisy:{source}:{k}:{draw}")
    profile = dict(base)
    for assumption in rng.sample(assumptions, k):
        profile[assumption] = rng.choice([s for s in STATES if s != base[assumption]])
    return profile


def sampled_changes(profile: dict[str, str], assumptions: list[str], count: int, seed: str) -> list[tuple[str, str]]:
    rng = random.Random(f"{PREFIX}:changes:{seed}")
    options = [(a, s) for a in assumptions for s in STATES if s != profile[a]]
    return rng.sample(options, count)


def lattice_sample(categories: list[str], size: int) -> list[tuple[str, ...]]:
    return random.Random(f"{PREFIX}:tool-postures").sample(list(itertools.product(STATES, repeat=len(categories))), size)


def encode(profile: dict[str, str], assumptions: list[str]) -> str:
    return "".join(profile[a][0] for a in assumptions)


def decode(text: str, assumptions: list[str]) -> dict[str, str]:
    names = {"D": "Dissatisfied", "U": "Unknown", "S": "Satisfied"}
    return {a: names[c] for a, c in zip(assumptions, text)}
