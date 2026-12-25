# M3.3d Results (Stage A): Knowledge Change and Stale Results

Evaluated image `thesis-factsheet-example:c4936bd`; running example F1 with its override file. One edit of each kind in a copy of the knowledge snapshot (the tool reads the edited copy through `--data-dir`; the independent calculator reads the same edit applied to its copy of the snapshot). *Changed records* are the (technique, consequence) records of the factsheet whose impact rating, ratings, risk level, or treatment list differ from the unedited run. The calculator recomputes ratings from the weights and profiles; the tool reads precomputed ratings and risk levels.

Chosen parameters (chosen with the calculator on the baseline before the edited runs):

```
{
 "baseline_scenario": "csro:ImageSecurityFocusedScenario",
 "impact": {
  "impact": "csro:ResourceExhaustionDoS_ImageSecurityFocusedScenario",
  "from": "csro:Critical",
  "to": "csro:Disastrous"
 },
 "weight": {
  "weight": "csro:ContainerPtraceProcessDiscovery_Exploitability_AUTH-1_Weight",
  "value": "9.0",
  "assumption": "csro:AUTH_1",
  "technique": "csro:ContainerPtraceProcessDiscovery",
  "old": "0.0"
 },
 "scenario": {
  "scenario": "csro:MixedScenario",
  "assumption": "IMG-1",
  "state": "Satisfied",
  "node": "csro:MixedScenario_IMG_1",
  "ratings_change": false
 }
}
```

| Edit | Tool exit | Changed records: tool | Changed records: calculator | Same set | Tool equals calculator after the edit | Matched scenario equal | Changed parts (tool) | Changed parts (calculator) |
|---|---|---|---|---|---|---|---|---|
| E1-impact-rating | 0 | 1 | 1 | yes | no | yes | impact rating 1 | impact rating 1, risk level 1 |
| E2-weight | 0 | 1 | 1 | yes | no | yes | treatments 1 | exploitability 1, likelihood 1, treatments 1 |
| E3-scenario-profile | 0 | 5 | 5 | yes | yes | yes | exploitability 5, likelihood 5, risk level 3, exposure 2 (scenario changed) | exploitability 5, likelihood 5, risk level 3, exposure 2 (scenario changed) |
| E4-new-technique | 0 | 1 | 1 | yes | yes | yes | action added or removed 1 | action added or removed 1 |
| E5a-verifier-existing-trait | 0 | 1 | 1 | yes | yes | yes | treatments 1 (states: RTS-7) | treatments 1 (states: RTS-7) |
| E5b-verifier-new-trait | 0 | 0 | 1 | no | no | yes | none | treatments 1 (states: RTS-6) |

## Components That Have to Change per Kind of Edit

| Kind of edit | Components |
|---|---|
| an impact rating | ontology source; ratings export query (the risk level is precomputed from likelihood and impact rating); tool code none; image or data directory |
| an assumption weight | ontology source; rule export; ratings export query (exploitability, exposure, likelihood, risk are precomputed); tool code none; image or data directory |
| a scenario assignment (one assumption state of a scenario profile) | ontology source (scenario assignment); ratings export query (ratings of the scenario depend on its profile); tool code none; image or data directory |
| a new technique (clone of an existing one with its own trait requirement) | ontology source (technique, actions, impacts, weights); both export queries; tool code none; image or data directory |
| a new detector from an existing trait (verifier link only) | ontology source (verifier link); risk export; tool code none (the trait is already extracted); image or data directory |
| a new detector from a new trait (verifier link and trait node) | ontology source (verifier link and trait); risk export; tool code (trait extractor must emit the trait); image or data directory |

## Identification of Outdated Stored Factsheets

The factsheet of the unedited run and the factsheet of an edited run contain no snapshot identifier, version, hash, or date (Card Q1.2, prediction 5); a stored factsheet cannot be identified as outdated from its content, and nothing in the tool compares a factsheet with the current snapshot. See `m12ab_summary.md`.
