# M3.3b Results (held-out): Change Replay

Evaluated image `thesis-factsheet-example:c4936bd`; pairs of the frozen manifest (`pairs_manifest.json`), both revisions analysed in one container run per set. Classes from `classify.py`, overridden by the author's review where given. Pairs 136, tool runs without a result: 4. Time per pair (two analyses including process starts in the container): mean 1.37 s, maximum 2.94 s.

| Class | Pairs | Decision-relevant trait change equals expected | Action change equals expected | Factsheet changed | Factsheet unchanged |
|---|---|---|---|---|---|
| service-level | 28 | 23/28 (82.1%) | 26/28 (92.9%) | 28/28 (100.0%) | 0/28 (0.0%) |
| modelled-relevant | 3 | 1/3 (33.3%) | 1/3 (33.3%) | 3/3 (100.0%) | 0/3 (0.0%) |
| mixed | 2 | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 0/2 (0.0%) |
| modelled-other | 25 | 25/25 (100.0%) | 25/25 (100.0%) | 2/25 (8.0%) | 23/25 (92.0%) |
| unmodelled-relevant | 3 | 3/3 (100.0%) | 3/3 (100.0%) | 0/3 (0.0%) | 3/3 (100.0%) |
| irrelevant | 52 | 52/52 (100.0%) | 52/52 (100.0%) | 1/52 (1.9%) | 51/52 (98.1%) |
| identical | 13 | 13/13 (100.0%) | 13/13 (100.0%) | 0/13 (0.0%) | 13/13 (100.0%) |
| unresolved | 6 | 6/6 (100.0%) | 6/6 (100.0%) | 0/6 (0.0%) | 6/6 (100.0%) |

Service-level pairs (a service added or removed): the decision-relevant trait change includes the traits of the added or removed services compared with the expected traits of those services.

Tool service set equals the services parsed from the file at both revisions (all pairs): 132/132 (100.0%); service-level pairs: 28/28 (100.0%). Service-level pairs with a setting change in a common service as well: 2.


No-operation stability (identical and irrelevant pairs): factsheet unchanged in 64/65 (98.5%); of the identical pairs 13/13 (100.0%).

Components that changed in no-operation pairs: traits 1.

Deviations of the decision-relevant traits from the expected ones, by trait (pairs in which it occurs):

| Trait | Deviation | Pairs | Examples |
|---|---|---|---|
| `external_network` | expected but absent in the tool | 2 | P0189, P0253 |
| `privileged_host_volume` | expected but absent in the tool | 2 | P0000, P0226 |
| `external_network` | reported by the tool but not expected | 2 | P0254, P0256 |
| `cap_add_CAP_NET_ADMIN` | expected but absent in the tool | 1 | P0283 |
| `cap_add_CAP_SYS_ADMIN` | expected but absent in the tool | 1 | P0283 |
| `cap_add_CAP_SYS_MODULE` | expected but absent in the tool | 1 | P0283 |
| `cap_add_CAP_SYS_PTRACE` | expected but absent in the tool | 1 | P0283 |

Unmodelled security-relevant pairs with unchanged output: 3/3 (100.0%).

Pairs per repository (max 15); repositories: 20.
