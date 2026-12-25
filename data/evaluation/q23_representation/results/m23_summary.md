# Q2.3 Results: Adaptable Representation

Design analysis and demonstration; the role matrix and the classification of needs are author-judged. Statement identifiers refer to the coded interview records; no statement content is reproduced.

## M2.3a Representation Inventory

Commands of the evaluated tool run on the running example F1 (with its Dockerfile and override file) in the image `thesis-factsheet-example:c4936bd`: `generate-factsheet`, `extract-traits`, and `treatment-report`. The tool offers no other view (`--help` lists three commands) and no role-specific output.

| Representation | Command | Options | Content | Transformations applied |
|---|---|---|---|---|
| Factsheet | `generate-factsheet` | `--data-dir`, `--dockerfile`, `--help`, `--overrides`, `--pretty`, `-o, --output` | one entry per service: 45 assumption states (with descriptions, categories, required verifier traits, origins), 10 deployment traits with sources, the matched scenario with its 45-state profile, 6 attack actions with technique, ratings, risks, and 143 listed treatments with state, weights, and effect descriptions | pruning of treatments addressing Satisfied assumptions; embedding of the knowledge nodes |
| Trait view | `extract-traits` | `--help`, `--pretty`, `--service` | deployment traits with sources for one service or all services; 8 traits for F1 without the Dockerfile (the factsheet lists 10 including Dockerfile traits) | none beyond trait extraction; Dockerfile traits are not included |
| Treatment report | `treatment-report` | `--help`, `--pretty`, `-o, --output` | summary counts per risk level, treatments by risk level, and a flat list (55 entries) | grouping by the risk level of the action, deduplication by treatment identifier within a level, omission of the treatment context (state, weights, effect descriptions) |

Verification on F1: the treatment report lists 55 treatments in 2 risk-level group(s) (Moderate 31, Minor 24); counted independently from the factsheet the distinct treatments per risk level are Moderate 31, Minor 24; match: True. Items of the report carry the keys `@id`, `@type`, `csro:addresses`, `csro:description`, `rdfs:label`; the treatment context (state and action-specific weights) is omitted in every item: True. The factsheet lists 143 treatment entries over 6 actions, of which 32 are distinct.

Layering is limited to these three representations: the factsheet (full, 287 KiB for the service), the trait view, and the treatment report (40 KiB). The tool has no field that selects a role.

## M2.3c Demonstration Views (Derived Without Recomputation)

Two small transformations of the factsheet: a condensed view for operators (risk levels and the top treatments ordered by modelled weight) and a development-focused view (trait source and treatments with guidance). They are run on the running example F1 and on one corpus service chosen by a seeded draw among the development headline services with at least one action (`q21-v1:q23-view`): `grafana` in `foikwuogu/aipir` (`deploy/compose/docker-compose.yml`). They show that the information exists, not that stakeholders can use it.

### Running example F1

### Operator view of service `analyzer` (condensed)

Matched scenario: Image Security Focused Scenario.

| Attack technique | Likelihood | Risk level |
|---|---|---|
| ContainerPtraceInjection | Unlikely | Moderate |
| ContainerDataFromLocalSystem | Unlikely | Moderate |
| ContainerExploitPublicFacingApp | Unlikely | Moderate |
| ContainerCgroupDoS | VeryUnlikely | Minor |
| ContainerCgroupResourceHijacking | VeryUnlikely | Minor |
| ContainerPtraceProcessDiscovery | Unlikely | Moderate |

Top 5 treatments by the largest modelled total weight over the actions (computed here; the factsheet lists treatments in export order):

| Treatment | Addresses | State | Largest total weight |
|---|---|---|---|
| Implement App Armor | RTS-5 | Unknown | 6 |
| Implement SELinux | RTS-6 | Unknown | 6 |
| Implement Seccomp | RTS-4 | Dissatisfied | 6 |
| Minimize Host Resource Access | RTS-7 | Unknown | 6 |
| Configure Host Firewall | NET-2 | Dissatisfied | 5 |

### Development-focused view of service `analyzer`

**ContainerPtraceInjection**

Required traits and their source in the artefact:

- `cap_add_CAP_SYS_PTRACE`: docker-compose {"services": {"analyzer": {"cap_add": ["SYS_PTRACE"]}}}
- `host_pid`: docker-compose {"services": {"analyzer": {"pid": "host"}}}

Listed treatments with implementation guidance (joined from the knowledge snapshot; the factsheet carries no guideline or implementing trait): 3 of 32 distinct treatments.

| Treatment | Addresses | State | Implementing trait | Guideline |
|---|---|---|---|---|
| Configure Host Firewall | NET-2 | Dissatisfied | host-level_firewall | https://docs.docker.com/network/bridge/ |
| Segment Networks | NET-1 | Dissatisfied | none | https://docs.docker.com/network/bridge/ |
| Enable Read Only Filesystem | RTS-2 | Unknown | read_only_filesystem | https://docs.docker.com/engine/reference/run/#read-only-containers |

### Corpus service (`foikwuogu/aipir`, service `grafana`)

### Operator view of service `grafana` (condensed)

Matched scenario: Basic Scenario.

| Attack technique | Likelihood | Risk level |
|---|---|---|
| ContainerExploitPublicFacingApp | Possible | Moderate |

Top 5 treatments by the largest modelled total weight over the actions (computed here; the factsheet lists treatments in export order):

| Treatment | Addresses | State | Largest total weight |
|---|---|---|---|
| Configure Host Firewall | NET-2 | Unknown | 5 |
| Encrypt Inter Container Communication | NET-3 | Unknown | 5 |
| Enforce API Authentication | AUTH-1 | Unknown | 5 |
| Implement Ingress Egress Controls | NET-4 | Unknown | 5 |
| Implement RBAC | AUTH-2 | Unknown | 5 |

### Development-focused view of service `grafana`

**ContainerExploitPublicFacingApp**

Required traits and their source in the artefact:

- `external_network`: docker-compose {"services": {"grafana": {"networks": ["default"]}}}

Listed treatments with implementation guidance (joined from the knowledge snapshot; the factsheet carries no guideline or implementing trait): 3 of 36 distinct treatments.

| Treatment | Addresses | State | Implementing trait | Guideline |
|---|---|---|---|---|
| Configure Host Firewall | NET-2 | Unknown | host-level_firewall | https://docs.docker.com/network/bridge/ |
| Segment Networks | NET-1 | Dissatisfied | none | https://docs.docker.com/network/bridge/ |
| Scan Container Images | IMG-1 | Unknown | dockerfile_no_findings, dockerfile_analyzed | none |

### Information missing for the views

- Operator view: the order by modelled weight is computed in the transformation (the factsheet lists treatments in export order); no business context or asset criticality; no record of pruned treatments; the matched scenario's fit is not stated.
- Development-focused view: the factsheet carries no guideline link or implementing trait for a treatment, so these are joined from the published knowledge snapshot; only 5 of the 45 treatments have guidance (M2.2a); the trait source gives service and key but no file name or line; traits from Docker's default capabilities have no location (M1.2a).

## M2.3b Role-by-Information Matrix (Design Analysis)

Cells are primary, secondary, or not needed, with the basis stated: the role definition of Chapter 4 (`Container Developers`: application functionality, deployment requirements, implementation constraints; `System Operators`: operational context, deployment constraints, protection goals, workflow requirements; `Security Experts`: threats, risk interpretation, suitable treatments) or the identifiers of the statements in which a participant stated the need. The matrix is design analysis and not a measure of preference; role and case are confounded in the interview evidence (no between-role claims). The `Platform Stakeholder` is not a core role and is reported separately (E1-P2-S10 and E1-P2-S12 are statements of that role).

| Information element | Container Developers | System Operators | Security Experts |
|---|---|---|---|
| Deployment traits with their sources | primary: Role definition: the Container Developer owns application functionality and implementation constraints, and the trait source (service and key) points to the setting to change | secondary: Role definition: operational context and deployment constraints; E4-P2-S8 (operators benefit from knowing what can go wrong) | secondary: Role definition: threats and risk interpretation; E4-P2-S15 (where risks come from and why) |
| Assumption states and verifiers | secondary: Role definition: deployment requirements; the five derivable states concern settings the developer controls | primary: Role definition: protection goals and operational context; most of the 40 states without a detector name host and organisational evidence (M1.3c) | primary: Role definition: risk interpretation; E4-P2-S15 |
| Matched context scenario | not needed: Role definition: no stated need for context matching; E4-P2-S14 (developers need no detailed risk information) | secondary: Role definition: operational context; E3-P2-S19, E4-P2-S13 (granularity depends on the use case and the users) | primary: Role definition: risk interpretation; E4-P2-S15 (why risks are rated as they are) |
| Attack actions and techniques | secondary: E4-P2-S7 (developers care about solving the setting quickly rather than the implied risk) | primary: E4-P2-S8 (operators benefit from information on what can go wrong) | primary: Role definition: threats; E4-P2-S14 (as many insights as possible) |
| Likelihood and risk levels | secondary: E4-P2-S3 (rating supports prioritisation), E6-P2-S13 (most critical findings first) | primary: E4-P2-S3, E4-P2-S16 (reporting to supervisors) | primary: Role definition: risk interpretation; E4-P2-S3 |
| Treatments with addressed assumption and state | primary: E4-P2-S14 (prioritised list with concrete treatment instructions), E4-P2-S7 | primary: E4-P2-S8 (implement countermeasures) | primary: Role definition: suitable treatments |
| Treatment weights and effect descriptions | not needed: E4-P2-S14 (no detailed risk information needed) | secondary: Role definition: protection goals; supports ordering of measures | primary: E4-P2-S14 (as many insights as possible); role definition: suitable treatments |
| Guideline links and implementing traits | primary: E4-P2-S14 (concrete instructions); E2-P2-S7 (support in deciding how to harden) | secondary: Role definition: workflow requirements | secondary: Role definition: suitable treatments; knows the guidance |

## M2.3c Needs Coverage

Needs on level of detail and presentation drawn from the statements linked to Q2.3 (stances F, Q, S, C and the descriptive context). Each need is classified as met by an existing representation, derivable by a deterministic transformation of the factsheet, or requiring a new function or missing information. Statements flagged out of scope (E3-P2-S20, E5-P2-S2) are not used. The extraction is a draft for the author's confirmation under the codebook.

| # | Need | Statements | Classification | Basis | Missing information or function |
|---|---|---|---|---|---|
| N1 | Condensed basic view for common users and developers next to a detailed view for security experts | E1-P2-S12, E4-P2-S13, E4-P2-S14 | derivable | The operator and development-focused views of M2.3c are condensed transformations of the factsheet; the full factsheet is the detailed view | none for the views shown; role selection needs an input from the user (which role) |
| N2 | Adjustable level of detail and a stepwise approach from an overview to detail | E5-P2-S18, E6-P2-S13, E6-P2-S14, E2-P2-S14 | derivable | Levels (overview of the critical findings, then actions, then treatments with weights) are filters over the factsheet; adjustment by the user at run time is an interface function | an interactive interface; the tool offers command-line output only |
| N3 | Prioritised list of risks with concrete treatment instructions for developers | E4-P2-S14, E4-P2-S3, E6-P2-S13 | partly derivable | Ordering by risk level and modelled total weight is a transformation (derivable; the factsheet lists treatments in export order); concrete instructions exist as guideline links for 5 of the 45 treatments only (requires a new function: guidance content) | implementation guidance for 40 of 45 treatments; the factsheet does not carry the guideline link (it is joined from the snapshot) |
| N4 | Origin and reason of a risk (where it comes from and why it is rated so) | E4-P2-S15 | partly derivable | Trait sources (service, key), states, the matched scenario and its profile are in the factsheet; the explanation of the rating needs the published rule weights (L5) | line-level root cause (no line in Compose sources), the fit score of the scenario, the origin of each state (M1.2b) |
| N5 | Granularity determined by the related treatment measure | E1-P2-S11 | derivable | Grouping of risks by treatment is a transformation of the treatment lists | none |
| N6 | Template or framework in which risks are represented | E3-P2-S18 | requires a new function | A fixed schema for views is a design decision of the tool; the factsheet is one schema and the treatment report a second | a representation standard that the maintainer defines |
| N7 | High-level summary for supervisors, managers, or C-level reports | E4-P2-S16, E4-P4-S8 | requires a new function | A deterministic count-based summary (number of risks per level, top treatments) is derivable; a management summary in the sense stated needs business impact and asset criticality and an explanation in natural language | business context (protection goals, asset criticality), natural-language generation (no language model is integrated), the record of pruned treatments for completeness |
| N8 | Human-readable output for non-technical stakeholders, for instance through language models | E4-P1-S11, E4-P1-S15, E5-P2-S5, E6-P1-S8 | requires a new function | The text of the factsheet is machine-oriented; a template-based condensed view is derivable (N1) but a language-model presentation is a new function; E5-P2-S19 questions whether such a function would make a granularity feature unnecessary | language-model integration and its evaluation |
| N9 | User-friendly interface | E5-P2-S1 | requires a new function | The tool offers a command line (interfaces are inventoried in M3.2b) | an interface for the views |
| N10 | Support for different stakeholder backgrounds and perspectives | E2-P2-S3, E2-P2-S4, E4-P1-S18, E4-P2-S12 | requires missing information | Role-specific views are derivable only for the roles whose needs are modelled (M2.3b); a balance of technical and business perspectives needs business context | stakeholder background and perspective metadata, business impact |
| N11 | Low barrier and high-level warnings early in a DevSecOps adoption | E6-P2-S8, E6-P2-S9, E6-P2-S15, E6-P1-S14, E2-P2-S13 | derivable | The condensed operator view reduces the output to techniques, risk levels, and a few treatments | none; whether it meets the barrier requirement is not evaluated |

Needs: 11; classification counts: derivable 4; requires a new function 4; partly derivable 2; requires missing information 1. Not derivable without new functions: line-level root cause (no line in Compose sources), a record of pruned treatments, and management-level or natural-language summaries (no language model is integrated).
