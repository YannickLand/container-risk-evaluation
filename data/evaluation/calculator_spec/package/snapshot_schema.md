# Snapshot Structure

This document describes the structure of the two data files in `snapshot/`.
It describes how the data are laid out, not what the calculation does with them; the meaning of the data is given by the specification and the ontology.

## Format

Both files are JSON-LD documents (UTF-8) with two top-level keys: `@context` and `@graph`.
`@context` maps the prefixes `csro`, `rdfs`, `xsd`, `d3f`, `rdf`, `rdf4j`, `sesame`, `owl`, and `fn` to namespace IRIs; it is not needed for the calculation.
`@graph` is an array of node objects without nesting: every node has a unique `@id` (a compact IRI such as `csro:NET_1`) and a `@type`, and nodes refer to other nodes only by `{"@id": "<compact IRI>"}` objects.
The order of nodes in `@graph` is a property of the file and is preserved by JSON parsers.
`@type` is a string, except for the node `csro:Moderate`, which has the two types `csro:RiskLevel` and `csro:ImpactRating` (in either order).

Rules for reading property values:

- A property value is an object `{"@id": ...}`, a string, a literal object `{"@value": ..., "@type": ...}`, or an array of such values. Where the data hold exactly one value, it is written without an array; where they hold several, as an array. Never assume that a property that is an array in one node is an array in another node of the same type; handle both forms for every relation.
- Identifiers are opaque. Follow property links; do not derive relations from the spelling of identifiers.
- Decimal numbers are literal objects with string values, for example `{"@value": "2.0", "@type": "xsd:decimal"}`.
- All text properties are plain strings.

## Risk Export (`risk_export.jsonld`)

The graph has 2,315 nodes. Properties that carry the computed rating results of attack actions and risks (the exploitability, exposure, and likelihood ratings of attack actions and the risk level of risks) are not present in this copy of the file; they are to be computed.

| Node type | Nodes | Properties (value form) |
|---|---|---|
| `csro:ContextScenario` | 22 | `rdfs:label` (string); `csro:description` (string); `csro:includesAssumption` (array of `csro:AssumptionInScenario`); `csro:includesComponent` (array of `csro:Component`) |
| `csro:AssumptionInScenario` | 990 | `csro:forAssumption` (`csro:ContainerSecurityAssumption`); `csro:hasSatisfactionState` (`csro:SatisfactionState`) |
| `csro:SatisfactionState` | 3 | `csro:description`; the nodes are `csro:Satisfied`, `csro:Unknown`, `csro:Dissatisfied` |
| `csro:ContainerSecurityAssumption` | 45 | `csro:assumptionId` (string, for example `"NET-1"`); `csro:description`; `csro:belongsToCategory` (`csro:AssumptionCategory`); `csro:originatesFrom` (one or several `csro:ContainerSecurityStandardSection`); `csro:isVerifiableBy` (one `csro:ContainerDeploymentTrait`; present on 5 nodes); `csro:isVerifiableByAbsence` (one or several `csro:ContainerDeploymentTrait`; present on 2 nodes) |
| `csro:AssumptionCategory` | 9 | `rdfs:label`; `csro:description` |
| `csro:ContainerDeploymentTrait` | 18 | `csro:description` |
| `csro:ContainerAttackTechnique` | 15 | `csro:description`; `csro:referencesAttackTechnique` (`d3f:ATTACKEnterpriseTechnique`); `csro:requiresTrait` (one or several `csro:ContainerDeploymentTrait`) |
| `d3f:ATTACKEnterpriseTechnique` | 15 | `rdfs:label`; `d3f:attack-id`; `d3f:definition` |
| `csro:AttackAction` | 330 | `csro:description`; `csro:appliesTechnique` (`csro:ContainerAttackTechnique`); `csro:inContext` (`csro:ContextScenario`); `csro:affects` (one or several `csro:Component`); `csro:causesImpact` (one or several `csro:Impact`) |
| `csro:Component` | 5 | `rdfs:label`; `csro:description` |
| `csro:Impact` | 352 | `rdfs:label`; `csro:description`; `csro:hasImpactRating` (`csro:ImpactRating`); `csro:indicates` (`csro:Risk`) |
| `csro:Risk` | 352 | `rdfs:label`; `csro:description`; `csro:isTreatedBy` (array of `csro:RiskTreatment`) |
| `csro:RiskTreatment` | 45 | `rdfs:label`; `csro:description`; `csro:addresses` (`csro:ContainerSecurityAssumption`); `csro:isImplementedBy` (one or several `csro:ContainerDeploymentTrait`; present on 5 nodes); `csro:hasGuideline` (`csro:ContainerSecurityGuideline`; present on 5 nodes) |
| `csro:ContainerSecurityGuideline` | 4 | `rdfs:label`; `csro:description`; `csro:referenceUrl` |
| `csro:ContainerSecurityStandard` | 4 | `rdfs:label`; `csro:description` |
| `csro:ContainerSecurityStandardSection` | 89 | `csro:belongsToStandard`; `csro:sectionId` |
| Rating members | 3 + 3 + 5 + 3 + 3 | `csro:ExploitabilityRating` (`csro:LowExploitability`, `csro:MediumExploitability`, `csro:HighExploitability`), `csro:ExposureRating` (`csro:LowExposure`, `csro:MediumExposure`, `csro:HighExposure`), `csro:Likelihood` (`csro:VeryUnlikely`, `csro:Unlikely`, `csro:Possible`, `csro:Likely`, `csro:VeryLikely`; property `rdfs:label`), `csro:RiskLevel` (`csro:Minor`, `csro:Significant`, `csro:Major`; property `rdfs:label`; `csro:Moderate` is the shared node described above), `csro:ImpactRating` (`csro:Critical`, `csro:Disastrous`; `csro:Moderate`); the first two groups have the property `csro:description` |

Each of the 22 scenarios includes exactly 45 `csro:AssumptionInScenario` nodes, one for each assumption.

## Rule Export (`rule_export.jsonld`)

The graph has 1,604 nodes.
It contains no scenarios, attack actions, impacts, risks, or treatments.

| Node type | Nodes | Properties (value form) |
|---|---|---|
| `csro:ExploitabilityCalculationRule` | 15 | `csro:appliesTo` (`csro:ContainerAttackTechnique`); `csro:hasWeight` (array of 45 `csro:AssumptionWeight`) |
| `csro:ExposureCalculationRule` | 15 | `csro:appliesTo` (`csro:ContainerAttackTechnique`); `csro:hasWeight` (array of 45 `csro:AssumptionWeight`) |
| `csro:AssumptionWeight` | 1,350 | `csro:refersToAssumption` (`csro:ContainerSecurityAssumption`); `csro:weightValue` (decimal literal); `csro:effectDescription` (string) |
| `csro:LikelihoodCalculationRule` | 9 | `csro:hasExploitabilityRating`; `csro:hasExposureRating`; `csro:resultsIn` (`csro:Likelihood`) |
| `csro:RiskCalculationRule` | 20 | `csro:hasLikelihoodRating` (`csro:Likelihood`); `csro:hasImpactRating` (`csro:ImpactRating`); `csro:resultsIn` (`csro:RiskLevel`) |
| `csro:ContainerAttackTechnique` | 15 | `csro:description`; `csro:referencesAttackTechnique` |
| `csro:ContainerSecurityAssumption` | 45 | `csro:assumptionId`; `csro:description`; `csro:belongsToCategory`; `csro:originatesFrom` |
| Rating members and other nodes | | the exploitability, exposure, likelihood, risk-level, and impact-rating members (impact ratings here: `csro:Negligible`, `csro:Moderate`, `csro:Critical`, `csro:Disastrous`), `csro:AssumptionCategory`, `csro:ContainerSecurityStandard`, `csro:ContainerSecurityStandardSection`, and `d3f:ATTACKEnterpriseTechnique` nodes with the same properties as in the risk export |

Identifiers in the two files that denote the same thing are the same compact IRI (for example a technique, an assumption, or a rating member has the same `@id` in both files).
