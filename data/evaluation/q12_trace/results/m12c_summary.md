# M1.2c at Scale: Tool Against the Independent Calculator

Evaluated image `thesis-factsheet-example:c4936bd`. For every analysed service the calculator received the tool's own traits and the overrides given to the tool and recomputed the 45 assumption states, the matched scenario (with the tie-break), the attack actions, the ratings, and the treatments. Initial comparison; the calculator was not changed after the hand-oracle comparison. A service counts as agreeing on *impacts complete* when the tool reports every impact that the calculator derives and no other; *ratings* and *treatments* compare the impacts that both report (rating, exploitability, exposure, likelihood, risk level; treatment identity, state, and both weights). The sets overlap in content (hash seeds, before and after files, shared base fixtures), so service counts are not independent samples.

| Set | Runs | Services | States | Scenario | Action set | Impacts complete | Ratings of reported impacts | Treatments of reported impacts | All elements |
|---|---|---|---|---|---|---|---|---|---|
| Q1.1 base fixtures (5 hash seeds), relation variants, class C pairs | 1372 | 4270 | 4270/4270 (100.0%) | 4270/4270 (100.0%) | 4270/4270 (100.0%) | 4046/4270 (94.8%) | 4270/4270 (100.0%) | 4270/4270 (100.0%) | 4046/4270 (94.8%) |
| Q2.1 tool sample (22 scenarios, anchors, lattice, noisy profiles) | 4065 | 4065 | 4065/4065 (100.0%) | 4065/4065 (100.0%) | 4065/4065 (100.0%) | 4065/4065 (100.0%) | 4065/4065 (100.0%) | 4065/4065 (100.0%) | 4065/4065 (100.0%) |
| Trait-oracle fixtures (558, no overrides) | 555 | 611 | 611/611 (100.0%) | 611/611 (100.0%) | 611/611 (100.0%) | 606/611 (99.2%) | 611/611 (100.0%) | 611/611 (100.0%) | 606/611 (99.2%) |
| Development corpus, all 162 files (no overrides) | 162 | 841 | 841/841 (100.0%) | 841/841 (100.0%) | 841/841 (100.0%) | 841/841 (100.0%) | 841/841 (100.0%) | 841/841 (100.0%) | 841/841 (100.0%) |
| Development change-replay files (before and after, no overrides) | 307 | 2103 | 2103/2103 (100.0%) | 2103/2103 (100.0%) | 2103/2103 (100.0%) | 2103/2103 (100.0%) | 2103/2103 (100.0%) | 2103/2103 (100.0%) | 2103/2103 (100.0%) |
| M3.3a trait-gate sweep (44 fixtures and bases, no overrides) | 44 | 44 | 44/44 (100.0%) | 44/44 (100.0%) | 44/44 (100.0%) | 43/44 (97.7%) | 44/44 (100.0%) | 44/44 (100.0%) | 43/44 (97.7%) |
| SYS_MODULE service under 22 scenario profiles and all-Unknown | 23 | 23 | 23/23 (100.0%) | 23/23 (100.0%) | 23/23 (100.0%) | 0/23 (0.0%) | 23/23 (100.0%) | 23/23 (100.0%) | 0/23 (0.0%) |
| Total | 6528 | 11957 | 11957/11957 (100.0%) | 11957/11957 (100.0%) | 11957/11957 (100.0%) | 11704/11957 (97.9%) | 11957/11957 (100.0%) | 11957/11957 (100.0%) | 11704/11957 (97.9%) |

Services with a disagreement other than missing impacts: 0. Runs without output: 0; runs without a service document: 0.

Impacts that the calculator derives and the tool does not report: 253 in 253 services, all in services with a Kernel Module Loading action (253 services have that action, 253 of them lose an impact); impacts reported by the tool and not derived by the calculator: 0.

| Technique with missing impacts | Missing impacts | Services |
|---|---|---|
| ContainerKernelModuleLoading | 253 | 253 |

Services where the matched scenario was decided by a tie-break (D2): 171 of 11957.

Examples of other disagreements:

- none
