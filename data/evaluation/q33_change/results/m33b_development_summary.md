# M3.3b Results (development): Change Replay

Evaluated image `thesis-factsheet-example:c4936bd`; pairs of the frozen manifest (`pairs_manifest.json`), both revisions analysed in one container run per set. Classes from `classify.py` (no author review applied: pilot). Pairs 155, tool runs without a result: 3. Time per pair (two analyses including process starts in the container): mean 1.55 s, maximum 3.06 s.

| Class | Pairs | Decision-relevant trait change equals expected | Action change equals expected | Factsheet changed | Factsheet unchanged |
|---|---|---|---|---|---|
| service-level | 29 | 23/29 (79.3%) | 28/29 (96.6%) | 29/29 (100.0%) | 0/29 (0.0%) |
| modelled-relevant | 1 | 0/1 (0.0%) | 0/1 (0.0%) | 1/1 (100.0%) | 0/1 (0.0%) |
| modelled-other | 17 | 17/17 (100.0%) | 17/17 (100.0%) | 7/17 (41.2%) | 10/17 (58.8%) |
| irrelevant | 92 | 92/92 (100.0%) | 92/92 (100.0%) | 0/92 (0.0%) | 92/92 (100.0%) |
| identical | 9 | 9/9 (100.0%) | 9/9 (100.0%) | 0/9 (0.0%) | 9/9 (100.0%) |
| unresolved | 4 | 3/4 (75.0%) | 4/4 (100.0%) | 2/4 (50.0%) | 2/4 (50.0%) |

Service-level pairs (a service added or removed): the decision-relevant trait change includes the traits of the added or removed services compared with the expected traits of those services.

Tool service set equals the services parsed from the file at both revisions (all pairs): 152/152 (100.0%); service-level pairs: 29/29 (100.0%). Service-level pairs with a setting change in a common service as well: 2.


No-operation stability (identical and irrelevant pairs): factsheet unchanged in 101/101 (100.0%); of the identical pairs 9/9 (100.0%).

Deviations of the decision-relevant traits from the expected ones, by trait (pairs in which it occurs):

| Trait | Deviation | Pairs | Examples |
|---|---|---|---|
| `privileged_host_volume` | expected but absent in the tool | 4 | P0102, P0269, P0270, P0280 |
| `external_network` | reported by the tool but not expected | 1 | P0088 |
| `non-root_user` | reported by the tool but not expected | 1 | P0094 |
| `external_network` | expected but absent in the tool | 1 | P0162 |
| `privileged_port` | expected but absent in the tool | 1 | P0282 |

Unmodelled security-relevant pairs with unchanged output: 0/0.

Pairs per repository (max 15); repositories: 12.
