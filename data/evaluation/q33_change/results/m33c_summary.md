# M3.3c Results: Change Propagation

Evaluated image `thesis-factsheet-example:c4936bd`. A change is *global* when the matched scenario changes (all actions are re-rated) and *local* otherwise. *Identical record* means that an action present before and after has the same ratings, risk levels, and treatment lists. Re-derivation is a full re-run of the tool on the changed input.

| Change type | Pairs | Scenario changes (global) | Local changes | Local: actions with identical ratings | Local: actions with identical complete record | Components changed (pairs) |
|---|---|---|---|---|---|---|
| Setting change (class C pairs of the trait oracle) | 15 | 2 | 13 | 11/11 | 11/11 | traits 15, attack action set 7, assumption states 7, matched scenario 2, ratings 2, treatments 2 |
| Assumption-state change (Q2.1 tool sample pairs) | 3300 | 208 | 3092 | 18552/18552 | 4606/18552 | assumption states 3300, treatments 3300, matched scenario 208, ratings 208 |
| Scenario-level input (22 scenario profiles against all-Unknown) | 22 | 21 | 1 | 6/6 | 0/6 | assumption states 22, treatments 22, matched scenario 21, ratings 21 |

Setting changes (class C pairs) in detail:

| Setting | Components changed | Scenario changed |
|---|---|---|
| privileged | traits | no |
| pid: host | traits | no |
| cgroup: host | attack action set, traits | no |
| network_mode: host | assumption states, attack action set, traits | no |
| cap_add SYS_PTRACE | traits | no |
| cap_add NET_ADMIN | assumption states, traits | no |
| cap_add SYS_ADMIN | assumption states, attack action set, traits | no |
| cap_add SYS_MODULE | attack action set, traits | no |
| cap_drop of default capabilities (CHOWN, NET_RAW) | traits | no |
| cap_drop ALL | assumption states, matched scenario, ratings, traits, treatments | yes |
| read_only | assumption states, traits | no |
| user | assumption states, matched scenario, ratings, traits, treatments | yes |
| absolute bind volume | attack action set, traits | no |
| published port at 1024 versus 1023 | attack action set, traits | no |
| network internal | assumption states, attack action set, traits | no |
