# M3.1d Requested Artefact Types (Approved Classification)

Source: the anonymised, coded statements linked to Q3.1 (Part 4 prompt on artefacts to incorporate, and statements in other parts). Counts are counts of records (E1--E6), not of statements, and carry no statistical meaning with six records. A statement can raise more than one type. Statement identifiers refer to the coded statement table; no content is reproduced. Status of each type is taken from the instantiation as evaluated (image `thesis-factsheet-example:c4936bd`): supported (read and used), partly supported, not supported. Classification is the author's approved reading (2026-12-24) of a draft.

| Type | Records | Statements (stance) | Status | Basis |
|---|---|---|---|---|
| Docker Compose files | E2, E6 (2 of 6) | E2-P1-S13 (S), E2-P4-S2 (D), E6-P4-S1 (D), E6-P4-S4 (D) | supported | Input of the tool; M3.1a and M3.1b |
| Dockerfiles and images | E2, E6 (2 of 6) | E2-P1-S13 (S), E2-P4-S2 (D), E6-P4-S6 (F) | partly supported | A Dockerfile can be passed to Hadolint, but it is not resolved from `build:`; of 20 identifiers that the tool can emit, 1 is used by the knowledge base (M3.1c) |
| Kubernetes clusters | E6 (1) | E6-P3-S3 (C), E6-P4-S2 (D) | not supported | No manifest parser |
| Other container technologies (Podman) | E3 (1) | E3-P3-S3 (C) | not supported | The knowledge base and the extractors address Docker and Compose |
| Vulnerability scan results, scanner aggregation, vulnerability databases | E1, E2, E4, E5 (4) | E1-P4-S6 (F), E1-P5-S1 (F), E2-P4-S7 (F), E2-P4-S8 (Q), E4-P4-S12 (F), E5-P4-S6 (F), E5-P4-S8 (F) | not supported | No input of findings; the knowledge base holds no vulnerability data |
| Software dependencies and maintenance status | E2, E4 (2) | E2-P4-S7 (F), E4-P4-S12 (F), E4-P4-S13 (D), E4-P4-S14 (Q) | not supported | No dependency or image-content analysis |
| Questionnaires for security, threat, and risk assessment | E1, E5 (2) | E1-P4-S6 (F), E1-P5-S1 (F), E5-P4-S4 (F), E5-P4-S5 (S) | not supported | Answers could be entered by hand as assumption overrides (a manual step, M1.3d); no import |
| Certificates, certified configurations, compliance evaluations | E1, E4 (2) | E1-P4-S6 (F), E4-P4-S9 (F), E4-P4-S10 (D) | not supported | Compliance appears only as scenario profiles of the knowledge base, not as evidence about a deployment |
| Penetration-test reports and the penetration-testing perspective | E1, E3 (2) | E1-P4-S6 (F), E3-P5-S1 (F) | not supported | The second statement concerns new attack techniques in the knowledge base (knowledge extension), not an input artefact |
| Data and asset classifications, environment context information | E1 (1) | E1-P4-S6 (F) | not supported | Context enters through the scenario match and overrides; no asset information |
| Hardening measures and secrets management | E2, E6 (2) | E2-P1-S7 (F), E6-P4-S6 (F) | not supported | No secrets-management or hardening-tool input |
| Web server configuration and firewall rules | E2 (1) | E2-P4-S6 (D), E2-P4-S9 (D) | not supported | Raised as practice of other partners and the project, not requested |
| Security trainings and training certificates | E4 (1) | E4-P4-S11 (C) | not supported | The participant judges automated integration unrealistic; not a requested type |
| Container registry information | E6 (1) | E6-P4-S5 (D) | not supported | Raised as practice, not requested; only the image reference (tag, digest) in Compose is read |

Totals: 14 types; supported 1, partly supported 1, not supported 12. Types that at least one record requested (stance F in some statement): vulnerability information 4 records, questionnaires 2, certificates 2, dependencies and maintenance 2, penetration-test reports 2, hardening and secrets management 2, Dockerfiles 1, asset and context information 1.

Reading against prediction 8: Compose is supported and the types beyond Compose and Dockerfile are not supported, as predicted; Dockerfile support is partial because the Dockerfile is not resolved from `build:` and one of the 20 identifiers is used.
