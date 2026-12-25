# Program Interface

This document defines what the program must accept and produce.
It does not describe how risks are calculated; the calculation procedure is given only in the specification files.

## General

- Language and form: a Python 3.10+ package named `calculator` (standard library only) with the command-line entry `python -m calculator <command> [options]`.
- Snapshot paths are mandatory options of every command: `--risk-export <path>` and `--rule-export <path>`.
- Commands read one JSON document from `--input <path>` (UTF-8) and write one JSON document to `--output <path>` (UTF-8, `ensure_ascii` off, keys sorted, two-space indentation, final newline). The same functions must be importable as a library; each command corresponds to one function that takes the parsed input and the loaded snapshot and returns the output object.
- Identifiers of scenarios, techniques, attack actions, impacts, and treatments are the snapshot's compact IRIs as written in the data (for example `csro:BasicScenario`). Trait names are the local names without the `csro:` prefix (for example `host_pid`). Assumptions are identified by their `assumptionId` string (for example `NET-1`).
- State names are exactly `Satisfied`, `Unknown`, `Dissatisfied`. Rating names are exactly the names in the rating-value table of the specification (for example `Very Unlikely`, `Medium`).
- Numbers that result from exact arithmetic (scores and total weights) are written as decimal strings without exponent and without trailing zeros after the decimal point (`"32.5"`, `"53"`, `"0"`).
- JSON object key order is not significant. List order is as stated below.
- Invalid input (unknown assumption identifier or category code in an override, unknown state name, unknown scenario, malformed JSON) terminates with exit status 2 and an error message on standard error that names the offending value. Valid input never terminates with an error.

## Commands

### `states`

Evaluates the assumption states of one analysed service (the first calculation stage of the specification).

Input: `{"traits": [<trait name>...], "overrides": {<assumption id or category code>: <state name>...}}`.
`overrides` may be empty or absent. A key that contains a hyphen denotes one assumption identifier; a key without a hyphen denotes a category by the code that precedes the hyphen in the identifiers of that category's assumptions (for example `CIC`).

Output: `{"assumption_states": {<assumption id>: <state name>, ... (all assumptions in the snapshot)}, "ignored_traits": [<trait name>...]}`.
`ignored_traits` lists, sorted, the supplied trait names that do not occur in any relation of the snapshot.

### `scenario`

Scores all context scenarios against an evaluated profile and selects one.

Input: `{"assumption_states": {<assumption id>: <state name>, ...}}` (all assumptions).

Output:
```
{"scores": [{"scenario": <id>, "points": <integer>, "exact_matches": <integer>}, ...],
 "selected": <id>,
 "tie_stage": "none" | "exact_matches" | "order"}
```
`scores` lists every scenario of the snapshot, sorted by scenario identifier (the sort order of this list has no bearing on the selection). `tie_stage` is `none` if the highest total score is unique, `exact_matches` if several scenarios share the highest total score and the selection was decided by the number of exact state matches, and `order` if the selection was decided by the final tie-break of the specification.

### `ratings`

Derives the ratings of all techniques for one state profile (the rating stages of the specification).

Input: either `{"scenario": <id>}` (use the state profile of that scenario in the snapshot) or `{"profile": {<assumption id>: <state name>, ...}}` (use the supplied profile; all assumptions). Exactly one of the two keys is given.

Output:
```
{"techniques": [
  {"technique": <id>,
   "exploitability": {"score": <decimal string>, "total_weight": <decimal string>, "rating": <name>},
   "exposure":       {"score": <decimal string>, "total_weight": <decimal string>, "rating": <name>},
   "likelihood": <name>,
   "risks": [{"impact": <id or null>, "impact_rating": <name>, "risk_level": <name>}, ...]}, ...]}
```
`techniques` is sorted by technique identifier. With a `scenario` input, `risks` has one entry per impact that the scenario's attack actions of this technique cause, sorted by impact identifier. With a `profile` input, `impact` is `null` and `risks` has one entry for each distinct impact rating that occurs on the impacts of this technique's attack actions anywhere in the snapshot, sorted by the order Negligible, Moderate, Critical, Disastrous.

### `actions`

Determines the attack actions that apply to one service (the action-selection stage of the specification).

Input: `{"scenario": <id>, "traits": [<trait name>...]}`.

Output: `{"actions": [{"action": <id>, "technique": <id>, "required_traits": [<trait name>...], "impacts": [<id>...]}, ...]}`, with actions sorted by identifier and the lists sorted.

### `treatments`

Determines the treatments that remain for each risk of the applicable attack actions (the treatment stage of the specification).

Input: `{"scenario": <id>, "traits": [<trait name>...], "assumption_states": {<assumption id>: <state name>, ...}}`.

Output:
```
{"risks": [
  {"action": <id>, "impact": <id>,
   "treatments": [{"treatment": <id>, "assumption": <assumption id>, "state": <state name>,
                   "exploitability_weight": <decimal string>, "exposure_weight": <decimal string>}, ...]}, ...]}
```
`risks` has one entry per impact of each applicable attack action, sorted by action and then impact identifier; `treatments` is sorted by treatment identifier. The weights are those that the technique's exploitability and exposure rules assign to the addressed assumption.

### `all`

Runs the stages in sequence for one service.

Input: `{"service_id": <string>, "traits": [<trait name>...], "overrides": {...}}`.

Output:
```
{"service_id": <string>,
 "assumption_states": {...},
 "ignored_traits": [...],
 "scenario": {"scores": [...], "selected": <id>, "tie_stage": <string>},
 "ratings": {"techniques": [...]},
 "actions": [{"action": <id>, "technique": <id>, "required_traits": [...], "impacts": [<id>...],
              "risks": [{"impact": <id>, "impact_rating": <name>, "exploitability": <name>, "exposure": <name>,
                         "likelihood": <name>, "risk_level": <name>,
                         "treatments": [{"treatment": <id>, "assumption": <assumption id>, "state": <state name>,
                                         "exploitability_weight": <decimal string>, "exposure_weight": <decimal string>}, ...]}, ...]}, ...]}
```
`scenario` and `ratings` are the outputs of the commands of the same names for the evaluated profile and the selected scenario. `actions` contains only the applicable actions, sorted by identifier, with the ratings of the selected scenario.

### `link_check`

Compares the snapshot with itself; no input file is needed (`--input` is omitted).

Output: `{"risks_checked": <integer>, "differences": [{"risk": <id>, "only_in_snapshot": [<treatment id>...], "only_derived": [<treatment id>...]}, ...]}`.
For every risk in the risk export, the treatments linked to that risk in the snapshot are compared with the set of treatments that the specification says should be linked to a risk. `differences` lists only risks for which the two sets differ and is sorted by risk identifier.
