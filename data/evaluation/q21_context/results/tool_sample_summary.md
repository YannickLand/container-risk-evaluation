# Q2.1 Tool Sample: Sweep, Paired Contexts, Approximation, and Agreement With the Calculator

Evaluated image `thesis-factsheet-example:c4936bd`; running example F1 with complete override profiles from `manifest.json` (runs sha256 `d10f71292089...`); 4065 runs, 0 failed.

## Agreement of the Tool With the Calculator (all runs)

| Element | Agreeing runs |
|---|---|
| assumption states | 4065/4065 (100.0%) |
| matched scenario | 4065/4065 (100.0%) |
| set of attack actions (by technique) | 4065/4065 (100.0%) |
| ratings of the impacts the tool reports | 4065/4065 (100.0%) |
| treatments of the impacts the tool reports | 4065/4065 (100.0%) |

Runs in which the tool omits impacts that the calculator derives: 0 of 4065 (0 impacts in total; tool defect T1, only the first impact of an action is read).

## M2.1c Scenario Sweep (22 scenario profiles on F1)

- Profile selects itself: 22/22 (100.0%); selects itself or a scenario with an identical profile: 22/22 (100.0%); identical rating signature: 22/22 (100.0%).
- Attack action set identical to the all-Unknown run: 22/22 (100.0%).

| Technique | Likelihood levels across the 22 runs (count per level) |
|---|---|
| ContainerCgroupDoS | Very Unlikely 8, Unlikely 1, Possible 5, Likely 5, Very Likely 3 |
| ContainerCgroupResourceHijacking | Very Unlikely 8, Unlikely 1, Possible 5, Likely 5, Very Likely 3 |
| ContainerDataFromLocalSystem | Very Unlikely 7, Unlikely 2, Possible 6, Likely 3, Very Likely 4 |
| ContainerExploitPublicFacingApp | Very Unlikely 8, Unlikely 3, Possible 6, Very Likely 5 |
| ContainerPtraceInjection | Very Unlikely 6, Unlikely 3, Possible 5, Likely 3, Very Likely 5 |
| ContainerPtraceProcessDiscovery | Very Unlikely 7, Unlikely 10, Possible 5 |

## M2.1b Paired Contexts on Tool Output

| Base kind | Transition | Scenario changed | Outcome | Pairs |
|---|---|---|---|---|
| anchor | Dissatisfied->Satisfied | no | ratings unchanged | 4 |
| anchor | Dissatisfied->Unknown | no | ratings unchanged | 4 |
| anchor | Satisfied->Dissatisfied | no | ratings unchanged | 2 |
| anchor | Satisfied->Dissatisfied | yes | held, ratings increased | 11 |
| anchor | Satisfied->Unknown | no | ratings unchanged | 2 |
| anchor | Satisfied->Unknown | yes | held, ratings increased | 11 |
| anchor | Unknown->Dissatisfied | no | ratings unchanged | 72 |
| anchor | Unknown->Dissatisfied | yes | held, ratings increased | 1 |
| anchor | Unknown->Satisfied | no | ratings unchanged | 71 |
| anchor | Unknown->Satisfied | yes | ratings unchanged | 2 |
| lattice | Dissatisfied->Satisfied | no | ratings unchanged | 282 |
| lattice | Dissatisfied->Satisfied | yes | held, ratings decreased | 21 |
| lattice | Dissatisfied->Satisfied | yes | ratings unchanged | 6 |
| lattice | Dissatisfied->Satisfied | yes | violated | 14 |
| lattice | Dissatisfied->Unknown | no | ratings unchanged | 303 |
| lattice | Dissatisfied->Unknown | yes | held, ratings decreased | 9 |
| lattice | Dissatisfied->Unknown | yes | violated | 13 |
| lattice | Satisfied->Dissatisfied | no | ratings unchanged | 245 |
| lattice | Satisfied->Dissatisfied | yes | held, ratings increased | 22 |
| lattice | Satisfied->Dissatisfied | yes | ratings unchanged | 14 |
| lattice | Satisfied->Dissatisfied | yes | violated | 9 |
| lattice | Satisfied->Unknown | no | ratings unchanged | 255 |
| lattice | Satisfied->Unknown | yes | held, ratings increased | 21 |
| lattice | Satisfied->Unknown | yes | ratings unchanged | 6 |
| lattice | Satisfied->Unknown | yes | violated | 4 |
| lattice | Unknown->Dissatisfied | no | ratings unchanged | 249 |
| lattice | Unknown->Dissatisfied | yes | held, ratings increased | 9 |
| lattice | Unknown->Dissatisfied | yes | violated | 2 |
| lattice | Unknown->Satisfied | no | ratings unchanged | 300 |
| lattice | Unknown->Satisfied | yes | held, ratings decreased | 6 |
| lattice | Unknown->Satisfied | yes | ratings unchanged | 4 |
| lattice | Unknown->Satisfied | yes | violated | 6 |
| noisy | Dissatisfied->Satisfied | no | ratings unchanged | 198 |
| noisy | Dissatisfied->Satisfied | yes | ratings unchanged | 2 |
| noisy | Dissatisfied->Unknown | no | ratings unchanged | 172 |
| noisy | Dissatisfied->Unknown | yes | held, ratings decreased | 2 |
| noisy | Satisfied->Dissatisfied | no | ratings unchanged | 189 |
| noisy | Satisfied->Dissatisfied | yes | held, ratings increased | 4 |
| noisy | Satisfied->Dissatisfied | yes | ratings unchanged | 5 |
| noisy | Satisfied->Unknown | no | ratings unchanged | 236 |
| noisy | Satisfied->Unknown | yes | held, ratings increased | 3 |
| noisy | Unknown->Dissatisfied | no | ratings unchanged | 258 |
| noisy | Unknown->Satisfied | no | ratings unchanged | 250 |
| noisy | Unknown->Satisfied | yes | ratings unchanged | 1 |

Pairs 3300; violated 48/3300 (1.5%); scenario selected by the tool equals the calculator's selection for the changed profile in 3300/3300 (100.0%) of the pairs.

## M2.1d Approximation and Recovery on Tool Output

| Base kind | Bases | Likelihood differs (technique level) | Risk level differs (technique and consequence) | Mean differing states to matched scenario |
|---|---|---|---|---|
| anchor-base | 2 | 8/30 (26.7%) | 5/32 (15.6%) | 7.0 |
| lattice-base | 300 | 2551/4500 (56.7%) | 1842/4800 (38.4%) | 20.2 |
| noisy-base | 440 | 1242/6600 (18.8%) | 757/7040 (10.8%) | 5.5 |

Recovery of the source scenario by the number k of flipped states (tool sample, 2 draws per scenario):

| k | Draws | Same scenario | Same rating signature |
|---|---|---|---|
| 1 | 44 | 44/44 (100.0%) | 44/44 (100.0%) |
| 2 | 44 | 44/44 (100.0%) | 44/44 (100.0%) |
| 3 | 44 | 44/44 (100.0%) | 44/44 (100.0%) |
| 4 | 44 | 44/44 (100.0%) | 44/44 (100.0%) |
| 5 | 44 | 44/44 (100.0%) | 44/44 (100.0%) |
| 6 | 44 | 44/44 (100.0%) | 44/44 (100.0%) |
| 7 | 44 | 44/44 (100.0%) | 44/44 (100.0%) |
| 8 | 44 | 43/44 (97.7%) | 44/44 (100.0%) |
| 9 | 44 | 42/44 (95.5%) | 44/44 (100.0%) |
| 10 | 44 | 43/44 (97.7%) | 43/44 (97.7%) |
