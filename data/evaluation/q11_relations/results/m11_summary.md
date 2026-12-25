# Q1.1 Results: Output Stability of the Evaluated Tool

Tool image run with the jobs of `harness.py`; snapshot exports in the image match the calculator's source: {'risk_export_matches_calculator_input_source': True, 'rule_export_matches_calculator_input_source': True}.

## M1.1a Repeat Stability (base fixtures, five runs, PYTHONHASHSEED 0--4)

| Fixture | Runs | Distinct raw outputs | Distinct risk contents | Failed runs |
|---|---|---|---|---|
| F1 | 5 | 1 | 1 | 0 |
| F2 | 5 | 1 | 1 | 0 |
| F3 | 5 | 1 | 1 | 0 |
| F4 | 5 | 1 | 1 | 0 |
| F5 | 5 | 1 | 1 | 0 |
| F6 | 5 | 1 | 1 | 0 |

## M1.1b Equivalence Stability

Risk content = trait identifiers, assumption states, matched scenario, attack actions with all ratings and impacts, and treatments with their states and weights. Provenance (source details) is compared separately.

### Single-relation pairs

| Relation | Pairs | Identical | Different | Tool run failed |
|---|---|---|---|---|
| A1 | 18 | 18 | 0 | 0 |
| A2 | 14 | 14 | 0 | 0 |
| A3 | 7 | 7 | 0 | 0 |
| A4 | 4 | 4 | 0 | 0 |
| A5 | 4 | 4 | 0 | 0 |
| A7 | 16 | 16 | 0 | 0 |
| A8 | 18 | 18 | 0 | 0 |
| A9 | 10 | 10 | 0 | 0 |
| B1 | 18 | 18 | 0 | 0 |

Probe A4r (relative bind sources, prediction 3 expects a violation): 3 pairs, identical 0, different 3.

### Compositions (each composition counted once per relation it contains)

| Relation | Compositions | Identical | Different | Tool run failed |
|---|---|---|---|---|
| A1 | 477 | 477 | 0 | 0 |
| A2 | 345 | 345 | 0 | 0 |
| A3 | 306 | 306 | 0 | 0 |
| A4 | 291 | 291 | 0 | 0 |
| A5 | 276 | 276 | 0 | 0 |
| A7 | 395 | 395 | 0 | 0 |
| A8 | 816 | 816 | 0 | 0 |
| A9 | 422 | 422 | 0 | 0 |
| B1 | 448 | 448 | 0 | 0 |

Compositions with a deviation: 0/1200 (0.0%). Provenance (source details) identical in 1309/1312 (99.8%) of the pairs with a tool output; by kind: different/single 3, same/composed 1200, same/single 109.

## Deviations of M1.1b (grouped by relation, base, components, and traits)

| Relation | Base | Differing components | Differing traits | Pairs | Example |
|---|---|---|---|---|---|
| A4r | F4 | traits |  | 1 | `F4-single-A4r-0` |
| A4r | F5 | traits |  | 1 | `F5-single-A4r-0` |
| A4r | F6 | traits | named_volume | 1 | `F6-single-A4r-0` |

## M1.1c Sensitivity (class C pairs of frozen oracle fixtures)

Predicted trait change = the oracle's trait difference restricted to traits with a tool counterpart. Predicted downstream content = the independent calculator applied to the tool's own base traits plus the predicted change. A pair passes a column when the tool's output for the second fixture equals the prediction.

| Setting | Trait change as predicted | Scenario | Assumption states | Attack action set | Ratings, impacts, treatments | Impacts the tool does not report | Components changed in the tool |
|---|---|---|---|---|---|---|---|
| privileged | no | yes | no | no | yes | 0 | traits |
| pid: host | yes | yes | yes | yes | yes | 0 | traits |
| cgroup: host | yes | yes | yes | yes | yes | 0 | actions, traits |
| network_mode: host | no | yes | no | no | yes | 0 | actions, states, traits |
| cap_add SYS_PTRACE | yes | yes | yes | yes | yes | 0 | traits |
| cap_add NET_ADMIN | yes | yes | yes | yes | yes | 0 | states, traits |
| cap_add SYS_ADMIN | yes | yes | yes | yes | yes | 0 | actions, states, traits |
| cap_add SYS_MODULE | yes | yes | yes | yes | yes | 1 | actions, traits |
| cap_drop of default capabilities (CHOWN, NET_RAW) | yes | yes | yes | yes | yes | 0 | traits |
| cap_drop ALL | yes | yes | yes | yes | yes | 0 | actions, scenario, states, traits |
| read_only | yes | yes | yes | yes | yes | 0 | states, traits |
| user | yes | yes | yes | yes | yes | 0 | actions, scenario, states, traits |
| absolute bind volume | yes | yes | yes | yes | yes | 0 | actions, traits |
| published port at 1024 versus 1023 | yes | yes | yes | yes | yes | 0 | actions, traits |
| network internal | yes | yes | yes | yes | yes | 0 | actions, states, traits |

Pairs with exactly the predicted trait change: 13/15 (86.7%).
