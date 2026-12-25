# M3.3d Results: Knowledge Change and Stale Results

Evaluated image `thesis-factsheet-example:c4936bd`; running example F1 with its override file. Stage A: one edit of each kind in a copy of the knowledge snapshot, read by the tool through `--data-dir` and by the independent calculator (details and chosen parameters in `m33d_stage_a_summary.md`). Stage B: one edit carried through the export queries (GraphDB 10.8.14, free edition, repository loaded with the published ontology `csro.ttl`).

## Stage A: Edits of the Snapshot Copy

The tool reads the precomputed ratings and risk levels from the risk export and only the weights of treatments from the rule export; the calculator recomputes ratings from weights and profiles. Parameters were chosen with the calculator on the baseline before the edited runs.

| Edit | Tool | Calculator | Reading |
|---|---|---|---|
| Impact rating of one reported impact (Critical to Disastrous) | impact rating changes, risk level unchanged | impact rating and risk level change | The risk level is precomputed: stale until the export is regenerated |
| Exploitability weight of one assumption of a reported technique (0 to 9) | treatment weight changes only | exploitability rating, likelihood, and treatment weight change | Ratings are precomputed: stale until the export is regenerated |
| Scenario assignment: one state of a scenario profile (the edited scenario becomes the match) | matched scenario changes (reads the profile), ratings of the reported techniques unchanged | same | The match follows the edit; the edit did not change a rating that F1 reports, so staleness is not visible in this case |
| New technique (a clone of an existing technique with its own trait requirement, added to the export) | new action reported | new action reported | An edit of the export takes effect; the ontology must be exported again to produce such nodes |
| New detector from an existing trait (verifier link) | assumption state and treatments change | same | Data-driven: no tool code is needed when the trait is already extracted |
| New detector from a new trait (verifier link and trait node) | no change | change when the trait is supplied as input | The trait extractor (tool code) must emit the new trait |

Components that have to change per kind of edit are listed in `m33d_stage_a_summary.md` (ontology source, export queries, tool code only for a new trait, image or data directory). A stored factsheet contains no snapshot identifier, version, hash, or date; it cannot be identified as outdated from its content, and nothing in the tool compares it with the current snapshot (`m12ab_summary.md`).

## Stage B: Edit Through the Export Query

Reproduction of the exports from the published ontology (triple level, JSON-LD parsed with rdflib; GraphDB with the empty ruleset): risk export 23,911 triples regenerated, all contained in the shipped export (23,986); rule export 7,630 triples regenerated, all contained in the shipped export (7,705). The 75 triples per export that are missing are the 15 ATT&CK technique descriptions that come from the external D3FEND ontology and are not part of `csro.ttl`; they were added from the shipped export for the tool runs (`compare_exports.py`, `stage_b_risk_comparison.json`, `stage_b_rule_comparison.json`). Query times in this environment: 15 s (risk export) and 10 s (rules export). The first rules query run crashed the GraphDB JVM (SIGSEGV) with default memory settings and succeeded after a restart with `-Xmx3g`.

Pipeline check: the tool run on the regenerated, compacted unedited exports gives the same records, states, and matched scenario as the run on the shipped exports (`regenerated_base_equals_shipped_base`: true).

Edit carried through: the exploitability weight of Stage A (`ContainerPtraceProcessDiscovery`, AUTH-1, 0 to 9) was changed in GraphDB with a SPARQL update, both exports were regenerated, and the tool and the calculator were run on the regenerated edited exports:
- the tool changes exploitability, likelihood, and treatments for the one dependent record (`ContainerPtraceProcessDiscovery`, `HostProcessInformationDisclosure`), where it changed only the treatment weight in Stage A without regeneration;
- the tool equals the calculator after regeneration (records, states, scenario), and the changed record equals the calculator's expectation computed from the edit (Stage A);
- the regeneration after the edit takes about 25 s (15 s and 10 s for the two queries) on this machine, plus the conversion to the tool's compact JSON-LD form (`stage_b.py`) and the tool run.

## Predictions of Card Q3.3

- Prediction 4 (a knowledge edit takes effect only after the ratings export is regenerated): confirmed for the impact rating (risk level), the weight, and the scenario profile (ratings of the matched scenario are precomputed from its profile); a detector from an existing trait and a technique added to the export take effect directly.
- Prediction 5 (no snapshot identifier; stored factsheets not flagged): confirmed.
- The JSON-LD serialisation (compaction with the context of the shipped exports) is not documented in the published artefacts; it was reconstructed here, and the byte layout and the order of nodes of the shipped exports were not reproduced (only the triples and the tool output).

## Limits

One running example, one edit per kind, the edits of Stage A were applied to the export copies and not to the ontology (Stage B covers one edit end to end); the scenario edit did not change a rating visible in F1; the new technique is a clone in the export, not a technique designed in the ontology; the D3FEND triples are not part of the published ontology; GraphDB 10.8.14 free edition (the version used by the author for the shipped exports is not recorded).
