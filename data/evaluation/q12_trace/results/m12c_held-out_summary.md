# M1.2c at Scale: Tool Against the Independent Calculator

Evaluated image `thesis-factsheet-example:c4936bd`. For every analysed service the calculator received the tool's own traits and the overrides given to the tool and recomputed the 45 assumption states, the matched scenario (with the tie-break), the attack actions, the ratings, and the treatments. Initial comparison; the calculator was not changed after the hand-oracle comparison. A service counts as agreeing on *impacts complete* when the tool reports every impact that the calculator derives and no other; *ratings* and *treatments* compare the impacts that both report (rating, exploitability, exposure, likelihood, risk level; treatment identity, state, and both weights). The sets overlap in content (hash seeds, before and after files, shared base fixtures), so service counts are not independent samples.

| Set | Runs | Services | States | Scenario | Action set | Impacts complete | Ratings of reported impacts | Treatments of reported impacts | All elements |
|---|---|---|---|---|---|---|---|---|---|
| Held-out corpus, all files that were analysed (no overrides) | 83 | 437 | 437/437 (100.0%) | 437/437 (100.0%) | 437/437 (100.0%) | 437/437 (100.0%) | 437/437 (100.0%) | 437/437 (100.0%) | 437/437 (100.0%) |
| Held-out corpus sweep (22 scenario profiles and all-Unknown, complete overrides) | 1771 | 9637 | 9637/9637 (100.0%) | 9637/9637 (100.0%) | 9637/9637 (100.0%) | 9637/9637 (100.0%) | 9637/9637 (100.0%) | 9637/9637 (100.0%) | 9637/9637 (100.0%) |
| Total | 1854 | 10074 | 10074/10074 (100.0%) | 10074/10074 (100.0%) | 10074/10074 (100.0%) | 10074/10074 (100.0%) | 10074/10074 (100.0%) | 10074/10074 (100.0%) | 10074/10074 (100.0%) |

Services with a disagreement other than missing impacts: 0. Runs without output: 0; runs without a service document: 0.

Impacts that the calculator derives and the tool does not report: 0 in 0 services, all in services with a Kernel Module Loading action (0 services have that action, 0 of them lose an impact); impacts reported by the tool and not derived by the calculator: 0.

| Technique with missing impacts | Missing impacts | Services |
|---|---|---|
| none | 0 | 0 |

Services where the matched scenario was decided by a tie-break (D2): 0 of 10074.

Examples of other disagreements:

- none
