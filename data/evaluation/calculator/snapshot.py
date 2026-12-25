"""Load the two JSON-LD exports without inferring relations from identifiers."""

import json
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path


def _values(node, property_name):
    value = node.get(f"csro:{property_name}", [])
    return value if isinstance(value, list) else [value]


def _refs(node, property_name):
    return tuple(value["@id"] for value in _values(node, property_name))


def _one_ref(node, property_name):
    (reference,) = _refs(node, property_name)
    return reference


def _nodes(graph, type_name):
    iri = f"csro:{type_name}"
    for node in graph.values():
        types = node["@type"]
        if iri in (types if isinstance(types, list) else [types]):
            yield node


def _graph(path):
    return {
        node["@id"]: node
        for node in json.loads(Path(path).read_text(encoding="utf-8"))["@graph"]
    }


def _trait_names(node, property_name):
    return frozenset(ref.removeprefix("csro:") for ref in _refs(node, property_name))


@dataclass(frozen=True)
class Assumption:
    presence: frozenset[str]
    absence: frozenset[str]


@dataclass(frozen=True)
class Action:
    scenario: str
    technique: str
    impacts: tuple[str, ...]


@dataclass(frozen=True)
class Impact:
    rating: str
    risk: str


@dataclass(frozen=True)
class Snapshot:
    assumptions: dict[str, Assumption]
    traits: frozenset[str]
    profiles: dict[str, dict[str, str]]
    techniques: dict[str, frozenset[str]]
    actions: dict[str, Action]
    impacts: dict[str, Impact]
    risk_links: dict[str, frozenset[str]]
    treatment_assumptions: dict[str, str]
    exploitability_weights: dict[str, dict[str, Fraction]]
    exposure_weights: dict[str, dict[str, Fraction]]
    likelihood_matrix: dict[tuple[str, str], str]
    risk_matrix: dict[tuple[str, str], str]


# The export has no labels for these rating members.
_BAND_NAMES = {
    "csro:LowExploitability": "Low",
    "csro:MediumExploitability": "Medium",
    "csro:HighExploitability": "High",
    "csro:LowExposure": "Low",
    "csro:MediumExposure": "Medium",
    "csro:HighExposure": "High",
}


def _weights(graph, type_name, assumption_ids):
    result = {}
    for rule in _nodes(graph, type_name):
        weights = {}
        for reference in _refs(rule, "hasWeight"):
            weight = graph[reference]
            assumption = assumption_ids[_one_ref(weight, "refersToAssumption")]
            (literal,) = _values(weight, "weightValue")
            weights[assumption] = Fraction(literal["@value"])
        result[_one_ref(rule, "appliesTo")] = weights
    return result


def _matrix(graph, type_name, first, second, names):
    return {
        (names[_one_ref(rule, first)], names[_one_ref(rule, second)]):
        names[_one_ref(rule, "resultsIn")]
        for rule in _nodes(graph, type_name)
    }


def load_snapshot(risk_export, rule_export):
    """Read snapshot data from the supplied paths."""
    risk = _graph(risk_export)
    rules = _graph(rule_export)
    assumptions = {
        node["csro:assumptionId"]: Assumption(
            _trait_names(node, "isVerifiableBy"), _trait_names(node, "isVerifiableByAbsence")
        )
        for node in _nodes(risk, "ContainerSecurityAssumption")
    }
    assumption_ids = {
        node["@id"]: node["csro:assumptionId"]
        for node in _nodes(risk, "ContainerSecurityAssumption")
    }
    trait_ids = {node["@id"] for node in _nodes(risk, "ContainerDeploymentTrait")}
    used_traits = set()
    for graph in (risk, rules):
        for node in graph.values():
            for key, raw in node.items():
                if key.startswith("@"):
                    continue
                for value in raw if isinstance(raw, list) else [raw]:
                    if isinstance(value, dict) and value.get("@id") in trait_ids:
                        used_traits.add(value["@id"].removeprefix("csro:"))

    profiles = {}
    for node in _nodes(risk, "ContextScenario"):
        profile = dict.fromkeys(assumptions, "Unknown")
        for reference in _refs(node, "includesAssumption"):
            assignment = risk[reference]
            assumption = assumption_ids[_one_ref(assignment, "forAssumption")]
            state = _one_ref(assignment, "hasSatisfactionState")
            profile[assumption] = state.removeprefix("csro:")
        profiles[node["@id"]] = profile

    names = {
        **_BAND_NAMES,
        "csro:Negligible": "Negligible",
        "csro:Critical": "Critical",
        "csro:Disastrous": "Disastrous",
    }
    for type_name in ("Likelihood", "RiskLevel", "ImpactRating"):
        names.update({
            node["@id"]: node["rdfs:label"]
            for node in _nodes(rules, type_name) if "rdfs:label" in node
        })

    return Snapshot(
        assumptions=assumptions,
        traits=frozenset(used_traits),
        profiles=profiles,
        techniques={
            node["@id"]: _trait_names(node, "requiresTrait")
            for node in _nodes(risk, "ContainerAttackTechnique")
        },
        actions={
            node["@id"]: Action(
                _one_ref(node, "inContext"),
                _one_ref(node, "appliesTechnique"),
                tuple(sorted(set(_refs(node, "causesImpact")))),
            )
            for node in _nodes(risk, "AttackAction")
        },
        impacts={
            node["@id"]: Impact(
                names[_one_ref(node, "hasImpactRating")], _one_ref(node, "indicates")
            )
            for node in _nodes(risk, "Impact")
        },
        risk_links={
            node["@id"]: frozenset(_refs(node, "isTreatedBy")) for node in _nodes(risk, "Risk")
        },
        treatment_assumptions={
            node["@id"]: assumption_ids[_one_ref(node, "addresses")]
            for node in _nodes(risk, "RiskTreatment")
        },
        exploitability_weights=_weights(rules, "ExploitabilityCalculationRule", assumption_ids),
        exposure_weights=_weights(rules, "ExposureCalculationRule", assumption_ids),
        likelihood_matrix=_matrix(
            rules, "LikelihoodCalculationRule", "hasExploitabilityRating",
            "hasExposureRating", names,
        ),
        risk_matrix=_matrix(
            rules, "RiskCalculationRule", "hasLikelihoodRating", "hasImpactRating", names
        ),
    )
