# M2.1b and M2.1d on the Category-Level Lattice (Calculator)

Independent calculator, no tool run. 19683 postures (nine categories, three states each, every assumption of a category carrying the category's state), each paired with all 90 single-assumption changes: 1771470 pairs; run time 1282 s. Pair outcome: *violated* when a likelihood (per technique) or risk level (per technique and consequence) moves against the intended relation (increase after an improvement, decrease after a worsening); *held* when ratings move only in the intended direction; *ratings unchanged* otherwise.

## M2.1b Paired-Context Relation

| Outcome | Pairs |
|---|---|
| ratings unchanged | 1632834/1771470 (92.2%) |
| violated | 61478/1771470 (3.5%) |
| held, ratings decreased | 39507/1771470 (2.2%) |
| held, ratings increased | 37651/1771470 (2.1%) |

Pairs in which the matched scenario changes: 157415/1771470 (8.9%); pairs without a scenario change have unchanged ratings by construction (ratings come from the matched scenario).

| Transition | Pairs | Violated | Held | Ratings unchanged |
|---|---|---|---|---|
| Dissatisfied->Satisfied | 295245 | 13910/295245 (4.7%) | 19282/295245 (6.5%) | 262053/295245 (88.8%) |
| Dissatisfied->Unknown | 295245 | 10067/295245 (3.4%) | 13340/295245 (4.5%) | 271838/295245 (92.1%) |
| Satisfied->Dissatisfied | 295245 | 13457/295245 (4.6%) | 17967/295245 (6.1%) | 263821/295245 (89.4%) |
| Satisfied->Unknown | 295245 | 11226/295245 (3.8%) | 14591/295245 (4.9%) | 269428/295245 (91.3%) |
| Unknown->Dissatisfied | 295245 | 5354/295245 (1.8%) | 5093/295245 (1.7%) | 284798/295245 (96.5%) |
| Unknown->Satisfied | 295245 | 7464/295245 (2.5%) | 6885/295245 (2.3%) | 280896/295245 (95.1%) |

Largest violating step (ordinal levels) per violated pair: 1 level(s): 51078, 2 level(s): 8529, 3 level(s): 1806, 4 level(s): 65.

Violated pairs by the assumption that changes (top 10):

| Assumption | Pairs | Violated |
|---|---|---|
| RTS-3 | 39366 | 2257/39366 (5.7%) |
| NET-1 | 39366 | 2228/39366 (5.7%) |
| RTS-1 | 39366 | 2167/39366 (5.5%) |
| NET-2 | 39366 | 2076/39366 (5.3%) |
| IMG-1 | 39366 | 1984/39366 (5.0%) |
| RTS-2 | 39366 | 1848/39366 (4.7%) |
| AUTH-3 | 39366 | 1823/39366 (4.6%) |
| MON-5 | 39366 | 1804/39366 (4.6%) |
| MON-1 | 39366 | 1761/39366 (4.5%) |
| AUTH-1 | 39366 | 1746/39366 (4.4%) |

Ties in the changed profile: exact_matches 129971, none 1639755, order 1744; ties in the base postures: exact_matches 1498, none 18167, order 18.

Fit margin (points of the best scenario minus the second best) among the base postures, capped at 20:

| Margin | Postures |
|---|---|
| 0 | 1516 |
| 1 | 3168 |
| 2 | 3211 |
| 3 | 1743 |
| 4 | 1531 |
| 5 | 2521 |
| 6 | 992 |
| 7 | 679 |

Most frequent scenario switches that violate the relation:

| From | To | Violating pairs |
|---|---|---|
| MicroservicesScenario | BasicScenario | 6063 |
| EdgeComputingScenario | HardenedScenario | 4864 |
| BasicScenario | AirGappedScenario | 3592 |
| AirGappedScenario | MicroservicesScenario | 2528 |
| HardenedScenario | AirGappedScenario | 1988 |
| RuntimeHardenedScenario | HardenedScenario | 1976 |
| BasicScenario | MicroservicesScenario | 1974 |
| NetworkHardenedScenario | BasicScenario | 1966 |

## M2.1d Scenario Selection and Approximation

| Scenario | Postures selecting it |
|---|---|
| BasicScenario | 4227/19683 (21.5%) |
| EdgeComputingScenario | 2009/19683 (10.2%) |
| ImageSecurityFocusedScenario | 1925/19683 (9.8%) |
| HardenedScenario | 1899/19683 (9.6%) |
| MicroservicesScenario | 1411/19683 (7.2%) |
| AirGappedScenario | 1349/19683 (6.9%) |
| CICDSecurityScenario | 1338/19683 (6.8%) |
| MixedScenario | 1100/19683 (5.6%) |
| RapidPrototypeScenario | 978/19683 (5.0%) |
| OutdatedContainersScenario | 821/19683 (4.2%) |
| RuntimeHardenedScenario | 485/19683 (2.5%) |
| NetworkHardenedScenario | 473/19683 (2.4%) |
| BalancedContainerSecurityScenario | 455/19683 (2.3%) |
| DevelopmentScenario | 347/19683 (1.8%) |
| HybridCloudScenario | 296/19683 (1.5%) |
| OWASPCheatSheetCompliantScenario | 150/19683 (0.8%) |
| ProductionScenario | 141/19683 (0.7%) |
| HighRiskScenario | 112/19683 (0.6%) |
| OWASPTop10CompliantScenario | 102/19683 (0.5%) |
| NISTCompliantScenario | 51/19683 (0.3%) |
| CISCompliantScenario | 14/19683 (0.1%) |

Scenarios never selected: 1 of 22 (BasicContainerSecurityScenario).

Deployment-based rating versus reported rating (same rule, own states versus matched scenario's states): likelihood differs for 169593/295245 (57.4%) of technique cases and for at least one technique in 19418/19683 (98.7%) of the postures; risk level differs for 121104/314928 (38.5%) of technique and consequence cases and in at least one case for 18922/19683 (96.1%) of the postures.

Assumptions that differ between a posture and its matched scenario (of 45): mean 19.7, median 20, minimum 0, maximum 42.
