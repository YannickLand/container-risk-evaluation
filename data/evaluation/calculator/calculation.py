"""Deterministic calculation stages for one service."""

from collections import defaultdict
from fractions import Fraction


_SATISFACTION = {"Satisfied": Fraction(1), "Unknown": Fraction(1, 2), "Dissatisfied": Fraction(0)}
_FIT = {
    "Satisfied": {"Satisfied": 3, "Unknown": 1, "Dissatisfied": 0},
    "Unknown": {"Satisfied": 2, "Unknown": 3, "Dissatisfied": 2},
    "Dissatisfied": {"Satisfied": 0, "Unknown": 1, "Dissatisfied": 3},
}
_IMPACT_ORDER = ("Negligible", "Moderate", "Critical", "Disastrous")


class InputError(ValueError):
    """Input does not conform to the calculator interface."""


def _object(value, field):
    if not isinstance(value, dict):
        raise InputError(f"{field} must be an object: {value!r}")
    return value


def _field(data, field):
    if field not in data:
        raise InputError(f"missing field {field!r}")
    return data[field]


def _traits(data):
    supplied = _field(data, "traits")
    if not isinstance(supplied, list) or any(not isinstance(t, str) for t in supplied):
        raise InputError(f"traits must be a list of names: {supplied!r}")
    return supplied


def _check_state(state):
    if not isinstance(state, str) or state not in _SATISFACTION:
        raise InputError(f"unknown state name {state!r}")


def _profile(data, field, snapshot):
    profile = _object(_field(data, field), field)
    for assumption, state in profile.items():
        if assumption not in snapshot.assumptions:
            raise InputError(f"unknown assumption identifier {assumption!r}")
        _check_state(state)
    missing = snapshot.assumptions.keys() - profile.keys()
    if missing:
        raise InputError(f"missing assumption identifiers: {', '.join(sorted(missing))}")
    return profile


def _scenario_id(data, snapshot):
    name = _field(data, "scenario")
    if not isinstance(name, str) or name not in snapshot.profiles:
        raise InputError(f"unknown scenario {name!r}")
    return name


def states(data, snapshot):
    data = _object(data, "input")
    supplied = _traits(data)
    detected = set(supplied)
    overrides = _object(data.get("overrides", {}), "overrides")
    categories = {key.partition("-")[0] for key in snapshot.assumptions}
    for key, state in overrides.items():
        if "-" in key:
            if key not in snapshot.assumptions:
                raise InputError(f"unknown assumption identifier {key!r}")
        elif key not in categories:
            raise InputError(f"unknown category code {key!r}")
        _check_state(state)

    evaluated = {}
    for key, assumption in snapshot.assumptions.items():
        category = key.partition("-")[0]
        if key in overrides:
            state = overrides[key]
        elif category in overrides:
            state = overrides[category]
        elif detected & assumption.absence:
            state = "Dissatisfied"
        elif (assumption.presence or assumption.absence) and assumption.presence <= detected:
            state = "Satisfied"
        else:
            state = "Unknown"
        evaluated[key] = state
    return {
        "assumption_states": evaluated,
        "ignored_traits": sorted(trait for trait in supplied if trait not in snapshot.traits),
    }


def scenario(data, snapshot):
    data = _object(data, "input")
    profile = _profile(data, "assumption_states", snapshot)
    scores = []
    for name, candidate in snapshot.profiles.items():
        pairs = [(candidate[key], state) for key, state in profile.items()]
        scores.append({
            "scenario": name,
            "points": sum((_FIT[expected][actual] for expected, actual in pairs), Fraction(0)),
            "exact_matches": sum(expected == actual for expected, actual in pairs),
        })
    best_points = max(score["points"] for score in scores)
    contenders = [score for score in scores if score["points"] == best_points]
    best_matches = max(score["exact_matches"] for score in contenders)
    finalists = [score for score in contenders if score["exact_matches"] == best_matches]
    stage = "none" if len(contenders) == 1 else "exact_matches" if len(finalists) == 1 else "order"
    return {
        "scores": [
            {**score, "points": int(score["points"])}
            for score in sorted(scores, key=lambda score: score["scenario"])
        ],
        "selected": finalists[0]["scenario"],
        "tie_stage": stage,
    }


def _band(score, total):
    # Multiplication avoids a division by zero for an all-zero rule.
    if 3 * score >= 2 * total:
        return "Low"
    if 3 * score >= total:
        return "Medium"
    return "High"


def _decimal(value):
    """Format a terminating exact decimal without rounding or a decimal context."""
    prefix = "-" if value < 0 else ""
    whole, remainder = divmod(abs(value.numerator), value.denominator)
    digits = []
    while remainder:
        digit, remainder = divmod(10 * remainder, value.denominator)
        digits.append(str(digit))
    return prefix + str(whole) + ("." + "".join(digits) if digits else "")


def _weighted_rating(profile, weights):
    total = sum(weights.values(), Fraction(0))
    score = sum((weight * _SATISFACTION[profile[key]] for key, weight in weights.items()), Fraction(0))
    return {"score": _decimal(score), "total_weight": _decimal(total), "rating": _band(score, total)}


def ratings(data, snapshot):
    data = _object(data, "input")
    if ("scenario" in data) == ("profile" in data):
        raise InputError("ratings requires exactly one of 'scenario' and 'profile'")
    if "scenario" in data:
        selected = _scenario_id(data, snapshot)
        profile = snapshot.profiles[selected]
    else:
        selected = None
        profile = _profile(data, "profile", snapshot)

    impacts = defaultdict(set)
    for action in snapshot.actions.values():
        if selected is None or action.scenario == selected:
            impacts[action.technique].update(action.impacts)

    results = []
    for technique in sorted(snapshot.techniques):
        exploitability = _weighted_rating(profile, snapshot.exploitability_weights[technique])
        exposure = _weighted_rating(profile, snapshot.exposure_weights[technique])
        likelihood = snapshot.likelihood_matrix[exploitability["rating"], exposure["rating"]]
        if selected is None:
            observed = {snapshot.impacts[impact].rating for impact in impacts[technique]}
            targets = [(None, rating) for rating in _IMPACT_ORDER if rating in observed]
        else:
            targets = [
                (impact, snapshot.impacts[impact].rating) for impact in sorted(impacts[technique])
            ]
        results.append({
            "technique": technique,
            "exploitability": exploitability,
            "exposure": exposure,
            "likelihood": likelihood,
            "risks": [
                {"impact": impact, "impact_rating": severity,
                 "risk_level": snapshot.risk_matrix[likelihood, severity]}
                for impact, severity in targets
            ],
        })
    return {"techniques": results}


def actions(data, snapshot):
    data = _object(data, "input")
    selected = _scenario_id(data, snapshot)
    detected = set(_traits(data))
    applicable = []
    for name, action in sorted(snapshot.actions.items()):
        if action.scenario != selected:
            continue
        required = snapshot.techniques[action.technique]
        if required <= detected:
            applicable.append({
                "action": name,
                "technique": action.technique,
                "required_traits": sorted(required),
                "impacts": list(action.impacts),
            })
    return {"actions": applicable}


def _outstanding(snapshot, technique, impact, states):
    exploitability = snapshot.exploitability_weights[technique]
    exposure = snapshot.exposure_weights[technique]
    links = snapshot.risk_links[snapshot.impacts[impact].risk]
    results = []
    for treatment in sorted(links):
        assumption = snapshot.treatment_assumptions[treatment]
        state = states[assumption]
        if state != "Satisfied":
            results.append({
                "treatment": treatment,
                "assumption": assumption,
                "state": state,
                "exploitability_weight": _decimal(exploitability[assumption]),
                "exposure_weight": _decimal(exposure[assumption]),
            })
    return results


def treatments(data, snapshot):
    data = _object(data, "input")
    applicable = actions(data, snapshot)["actions"]
    profile = _profile(data, "assumption_states", snapshot)
    return {
        "risks": [
            {"action": action["action"], "impact": impact,
             "treatments": _outstanding(snapshot, action["technique"], impact, profile)}
            for action in applicable for impact in action["impacts"]
        ]
    }


def all(data, snapshot):
    data = _object(data, "input")
    service = _field(data, "service_id")
    if not isinstance(service, str):
        raise InputError(f"service_id must be a string: {service!r}")
    evaluated = states(data, snapshot)
    matched = scenario(evaluated, snapshot)
    selection = {"scenario": matched["selected"], "traits": data["traits"]}
    rated = ratings(selection, snapshot)
    by_technique = {row["technique"]: row for row in rated["techniques"]}
    applicable = actions(selection, snapshot)["actions"]
    for action in applicable:
        technique = action["technique"]
        row = by_technique[technique]
        selected_risks = {risk["impact"]: risk for risk in row["risks"]}
        action["risks"] = [
            {
                **selected_risks[impact],
                "exploitability": row["exploitability"]["rating"],
                "exposure": row["exposure"]["rating"],
                "likelihood": row["likelihood"],
                "treatments": _outstanding(snapshot, technique, impact, evaluated["assumption_states"]),
            }
            for impact in action["impacts"]
        ]
    return {
        "service_id": service, **evaluated, "scenario": matched, "ratings": rated, "actions": applicable
    }


def link_check(data, snapshot):
    derived_by_risk = defaultdict(set)
    derived_by_technique = {}
    for technique in snapshot.techniques:
        exploitability = snapshot.exploitability_weights[technique]
        exposure = snapshot.exposure_weights[technique]
        derived_by_technique[technique] = {
            treatment for treatment, assumption in snapshot.treatment_assumptions.items()
            if exploitability[assumption] > 0 or exposure[assumption] > 0
        }
    for action in snapshot.actions.values():
        for impact in action.impacts:
            risk = snapshot.impacts[impact].risk
            derived_by_risk[risk].update(derived_by_technique[action.technique])
    return {
        "risks_checked": len(snapshot.risk_links),
        "differences": [
            {"risk": risk, "only_in_snapshot": sorted(linked - derived_by_risk[risk]),
             "only_derived": sorted(derived_by_risk[risk] - linked)}
            for risk, linked in sorted(snapshot.risk_links.items())
            if linked != derived_by_risk[risk]
        ],
    }
