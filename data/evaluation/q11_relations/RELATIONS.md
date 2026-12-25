# Q1.1 Equivalence Relations and Fixtures

Pinned reference: Docker Compose 5.7.0, `config --format json`, project name `q11`, project directory = directory of the file, no environment file, no profile, empty environment.

Gate: for every variant the effective configuration (reference output) is compared with that of its base fixture after removing top-level extension fields and the scope-bound keys of B1 and sorting the order-insensitive lists. A member counts as reference-identical when the two agree; as identical after empty-option normalisation when they agree only after dropping the empty `bind: {}` object that the short volume syntax produces (the long syntax omits it); as identical after capability normalisation when they agree only after upper-casing capability names and removing the `CAP_` prefix (the reference passes capability names through unchanged, so this rests on engine behaviour and not on the Compose file reference); any other outcome is a failed pair.

## Relations

| Relation | Class | Meaning | Single-relation pairs | Reference-identical | After empty-option normalisation | After capability normalisation | Failed |
|---|---|---|---|---|---|---|---|
| A1 | A | order of services, mapping keys, and entries of order-insensitive lists (cap_add, cap_drop, ports, expose, volumes, devices; network lists excluded because their order can select the primary network) | 18 | 18 | 0 | 0 | 0 |
| A2 | A | capability names with or without the CAP_ prefix and in different letter case | 14 | 0 | 0 | 14 | 0 |
| A3 | A | ports in short and long syntax | 7 | 7 | 0 | 0 | 0 |
| A4 | A | absolute bind volumes in short and long syntax | 4 | 0 | 4 | 0 | 0 |
| A4r | A (probe) | relative bind volumes in short and long syntax (probe: prediction 3 of Card Q1.1 expects a violation) | 3 | 0 | 3 | 0 | 0 |
| A5 | A | service networks as list or as map without options | 4 | 4 | 0 | 0 | 0 |
| A7 | A | YAML anchors, aliases, and merge keys versus the expanded form | 16 | 16 | 0 | 0 | 0 |
| A8 | A | YAML layout: flow versus block style, comments, indentation, quoting, line endings, trailing newline, document start marker | 18 | 18 | 0 | 0 | 0 |
| A9 | A | presence of the obsolete top-level version key | 10 | 10 | 0 | 0 | 0 |
| B1 | B | keys outside the modelled scope: labels, container_name, restart, healthcheck, logging, stop_grace_period | 18 | 18 | 0 | 0 | 0 |

Relations not generated here:

- A10: tested in the harness, not generated here: override key forms (NET-2, NET_2, csro:NET_2, category) and override file formats (inline JSON, .conf, JSON file) are a tool interface, not Compose input
- A6: struck: user as string versus number; the reference rejects a numeric user (services.<name>.user must be a string), so the pair is not valid Compose input

## Base Fixtures

- F1: relations applicable: A1, A2, A3, A4, A5, A7, A8, A9, B1.
- F2: relations applicable: A1, A2, A5, A7, A8, A9, B1.
- F3: relations applicable: A1, A2, A4, A7, A8, A9, B1.
- F4: relations applicable: A1, A2, A3, A4, A4r, A5, A7, A8, A9, B1.
- F5: relations applicable: A1, A2, A3, A4, A4r, A5, A7, A8, A9, B1.
- F6: relations applicable: A1, A3, A4r, A7, A8, A9, B1.

Seeded compositions: 200 per base fixture (1200 in total, seed `q11-v1`); each composition applies one to four model-level relations and, with probability 0.7, a random layout (A8). Reference verdicts of the compositions: identical-after-capability-normalisation 336, identical-after-empty-option-normalisation 214, reference-identical 650.
Dependencies of the base F1: Dockerfile and override file are supplied unchanged with every F1 variant; order relations are Compose-only (dependency D1 of Card Q1.1).

## Sensitivity Pairs (class C, M1.1c)

Pairs of frozen trait-oracle fixtures that differ in one setting; the predicted change is the difference of the oracle's expected traits (documentation-derived, not from running the tool). Downstream components (assumption states, scenario, actions, treatments) are predicted later with the independent calculator.

| Setting | From | To | Predicted added traits | Predicted removed traits |
|---|---|---|---|---|
| privileged | `privileged-false` | `privileged-true` | `cap_add_CAP_AUDIT_CONTROL`, `cap_add_CAP_AUDIT_READ`, `cap_add_CAP_BLOCK_SUSPEND`, `cap_add_CAP_BPF`, `cap_add_CAP_CHECKPOINT_RESTORE`, `cap_add_CAP_DAC_READ_SEARCH` and 23 more | none |
| pid: host | `image-bare` | `pid-host` | `host_pid` | none |
| cgroup: host | `image-bare` | `cgroup-host` | `host_cgroup` | none |
| network_mode: host | `image-bare` | `network-mode-host` | `host_network` | none |
| cap_add SYS_PTRACE | `image-bare` | `cap-add-sys-ptrace-bare` | `cap_add`, `cap_add_CAP_SYS_PTRACE` | none |
| cap_add NET_ADMIN | `image-bare` | `cap-add-net-admin-bare` | `cap_add`, `cap_add_CAP_NET_ADMIN` | none |
| cap_add SYS_ADMIN | `image-bare` | `cap-add-sys-admin-bare` | `cap_add`, `cap_add_CAP_SYS_ADMIN` | none |
| cap_add SYS_MODULE | `image-bare` | `cap-add-sys-module-bare` | `cap_add`, `cap_add_CAP_SYS_MODULE` | none |
| cap_drop of default capabilities (CHOWN, NET_RAW) | `image-bare` | `cap-drop-default-subset` | `cap_drop` | `cap_add_CAP_CHOWN`, `cap_add_CAP_NET_RAW` |
| cap_drop ALL | `image-bare` | `cap-drop-all-upper` | `cap_drop`, `cap_drop: ALL` | `cap_add_CAP_AUDIT_WRITE`, `cap_add_CAP_CHOWN`, `cap_add_CAP_DAC_OVERRIDE`, `cap_add_CAP_FOWNER`, `cap_add_CAP_FSETID`, `cap_add_CAP_KILL` and 8 more |
| read_only | `read-only-false` | `read-only-true` | `read_only_filesystem` | none |
| user | `user-root-id` | `user-uid` | `non-root_user` | none |
| absolute bind volume | `image-bare` | `volume-bind-absolute` | `privileged_host_volume` | none |
| published port at 1024 versus 1023 | `ports-short-threshold-1024` | `ports-short-threshold-1023` | `privileged_port` | none |
| network internal | `networks-internal-false` | `networks-internal-true` | `internal_network` | `external_network` |
