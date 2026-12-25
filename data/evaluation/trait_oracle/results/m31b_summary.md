# M3.1b Results: Tool Against the Trait Oracle

Oracle `expected_traits.json` sha256 `0a79d2c2d97dff51c4e60441f2665062f10ee68932dc6ba65c966378e12d05de`; tool image id `sha256:eae9ca28841e31d69429e7456767106aee80e3933637e1f9a0aa0bf8fc7352c1`; trait extraction run without overrides on each fixture.

## Overall (valid fixtures)

| Measure | Result |
|---|---|
| Fixtures with exactly the expected traits | 0/540 (0.0%) |
| Same, ignoring traits that the tool never reports in any fixture (`container_image_name`) | 406/540 (75.2%) |
| Fixtures with at least one missed trait | 535/540 (99.1%) |
| Fixtures with at least one spurious trait | 29/540 (5.4%) |
| Tool failed or service not reported | 0 and 18 |
| Trait level, all traits with a counterpart: recall | 7829/9546 (82.0%) |
| Trait level, all traits with a counterpart: precision | 7829/7932 (98.7%) |
| Decision-relevant traits (17 in the snapshot): recall | 1082/1318 (82.1%) |
| Decision-relevant traits: precision | 1082/1105 (97.9%) |
| Expected traits without any tool counterpart (case-trait pairs) | 277 |
| Tool traits outside the ontology vocabulary reported (case-trait pairs) | 23 |

Decision-relevant traits: `cap_add_CAP_NET_ADMIN`, `cap_add_CAP_NET_BIND_SERVICE`, `cap_add_CAP_SYS_ADMIN`, `cap_add_CAP_SYS_MODULE`, `cap_add_CAP_SYS_PTRACE`, `cap_drop_all`, `dockerfile_no_findings`, `external_network`, `host-level_firewall`, `host_cgroup`, `host_network`, `host_pid`, `layer2_network`, `non-root_user`, `privileged_host_volume`, `privileged_port`, `read_only_filesystem`.

## By Case Category

| Category | Fixtures | Exact |
|---|---|---|
| combined | 31 | 0/31 (0.0%) |
| evasion | 89 | 0/89 (0.0%) |
| mapped | 309 | 0/309 (0.0%) |
| negative | 50 | 0/50 (0.0%) |
| unmodelled | 61 | 0/61 (0.0%) |

## By Trait (traits with any miss or spurious report, plus decision-relevant traits)

| Trait | Decision-relevant | True positive | Missed | Spurious |
|---|---|---|---|---|
| `container_image_name` |  | 0 | 535 | 0 |
| `external_network` | yes | 477 | 43 | 7 |
| `cap_add_CAP_SYS_PTRACE` | yes | 18 | 34 | 1 |
| `cap_add_CAP_AUDIT_CONTROL` |  | 5 | 28 | 0 |
| `cap_add_CAP_AUDIT_READ` |  | 5 | 28 | 0 |
| `cap_add_CAP_BLOCK_SUSPEND` |  | 5 | 28 | 0 |
| `cap_add_CAP_BPF` |  | 5 | 28 | 0 |
| `cap_add_CAP_CHECKPOINT_RESTORE` |  | 5 | 28 | 0 |
| `cap_add_CAP_CHOWN` |  | 505 | 23 | 5 |
| `cap_add_CAP_DAC_READ_SEARCH` |  | 5 | 28 | 0 |
| `cap_add_CAP_IPC_LOCK` |  | 5 | 28 | 0 |
| `cap_add_CAP_IPC_OWNER` |  | 5 | 28 | 0 |
| `cap_add_CAP_LEASE` |  | 5 | 28 | 0 |
| `cap_add_CAP_LINUX_IMMUTABLE` |  | 5 | 28 | 0 |
| `cap_add_CAP_MAC_ADMIN` |  | 5 | 28 | 0 |
| `cap_add_CAP_MAC_OVERRIDE` |  | 5 | 28 | 0 |
| `cap_add_CAP_MKNOD` |  | 504 | 22 | 6 |
| `cap_add_CAP_NET_ADMIN` | yes | 5 | 28 | 0 |
| `cap_add_CAP_NET_BROADCAST` |  | 5 | 28 | 0 |
| `cap_add_CAP_PERFMON` |  | 5 | 28 | 0 |
| `cap_add_CAP_SYSLOG` |  | 5 | 28 | 0 |
| `cap_add_CAP_SYS_ADMIN` | yes | 5 | 28 | 0 |
| `cap_add_CAP_SYS_BOOT` |  | 5 | 28 | 0 |
| `cap_add_CAP_SYS_MODULE` | yes | 5 | 28 | 0 |
| `cap_add_CAP_SYS_NICE` |  | 5 | 28 | 0 |
| `cap_add_CAP_SYS_PACCT` |  | 5 | 28 | 0 |
| `cap_add_CAP_SYS_RAWIO` |  | 5 | 28 | 0 |
| `cap_add_CAP_SYS_RESOURCE` |  | 5 | 28 | 0 |
| `cap_add_CAP_SYS_TIME` |  | 5 | 28 | 0 |
| `cap_add_CAP_SYS_TTY_CONFIG` |  | 5 | 28 | 0 |
| `cap_add_CAP_WAKE_ALARM` |  | 5 | 28 | 0 |
| `cap_add_CAP_AUDIT_WRITE` |  | 507 | 22 | 5 |
| `cap_add_CAP_DAC_OVERRIDE` |  | 507 | 22 | 5 |
| `cap_add_CAP_FOWNER` |  | 507 | 22 | 5 |
| `cap_add_CAP_FSETID` |  | 507 | 22 | 5 |
| `cap_add_CAP_KILL` |  | 507 | 22 | 5 |
| `cap_add_CAP_NET_BIND_SERVICE` | yes | 507 | 22 | 5 |
| `cap_add_CAP_NET_RAW` |  | 506 | 22 | 5 |
| `cap_add_CAP_SETFCAP` |  | 507 | 22 | 5 |
| `cap_add_CAP_SETGID` |  | 507 | 22 | 5 |
| `cap_add_CAP_SETPCAP` |  | 507 | 22 | 5 |
| `cap_add_CAP_SETUID` |  | 507 | 22 | 5 |
| `cap_add_CAP_SYS_CHROOT` |  | 507 | 22 | 5 |
| `privileged_host_volume` | yes | 17 | 19 | 1 |
| `host_network` | yes | 8 | 16 | 1 |
| `host_pid` | yes | 8 | 11 | 1 |
| `named_volume` |  | 10 | 3 | 7 |
| `privileged_flag` |  | 13 | 8 | 1 |
| `privileged_port` | yes | 12 | 7 | 2 |
| `internal_network` |  | 5 | 4 | 4 |
| `non-root_user` | yes | 3 | 0 | 3 |
| `internal_port` |  | 7 | 0 | 2 |
| `layer2_network` | yes | 3 | 0 | 2 |
| `cap_drop_all` | yes | 10 | 0 | 0 |
| `host_cgroup` | yes | 2 | 0 | 0 |
| `read_only_filesystem` | yes | 2 | 0 | 0 |

## By Key (fixtures that are not exact)

| Key | Fixtures | Exact |
|---|---|---|
| cap_add | 210 | 0/210 (0.0%) |
| networks | 39 | 0/39 (0.0%) |
| volumes | 35 | 0/35 (0.0%) |
| ports | 31 | 0/31 (0.0%) |
| interpolation | 27 | 0/27 (0.0%) |
| cap_drop | 18 | 0/18 (0.0%) |
| include | 18 | 0/18 (0.0%) |
| extension fields | 15 | 0/15 (0.0%) |
| profiles | 15 | 0/15 (0.0%) |
| network_mode | 14 | 0/14 (0.0%) |
| extends | 13 | 0/13 (0.0%) |
| configs | 12 | 0/12 (0.0%) |
| secrets | 10 | 0/10 (0.0%) |
| expose | 9 | 0/9 (0.0%) |
| user | 7 | 0/7 (0.0%) |
| volumes_from | 7 | 0/7 (0.0%) |
| anchors | 6 | 0/6 (0.0%) |
| extra_hosts | 6 | 0/6 (0.0%) |
| image | 6 | 0/6 (0.0%) |
| merge keys | 6 | 0/6 (0.0%) |
| security_opt | 6 | 0/6 (0.0%) |
| depends_on | 5 | 0/5 (0.0%) |
| devices | 5 | 0/5 (0.0%) |
| pid | 3 | 0/3 (0.0%) |
| privileged | 3 | 0/3 (0.0%) |
| read_only | 3 | 0/3 (0.0%) |
| cgroup | 2 | 0/2 (0.0%) |
| ipc | 2 | 0/2 (0.0%) |
| sysctls | 2 | 0/2 (0.0%) |
| tmpfs | 2 | 0/2 (0.0%) |
| cgroup_parent | 1 | 0/1 (0.0%) |
| userns_mode | 1 | 0/1 (0.0%) |
| uts | 1 | 0/1 (0.0%) |

## Tool Traits Outside the Vocabulary (fixtures reporting them)

| Trait | Fixtures |
|---|---|
| `cap_add_CAP_$ORACLE_CAPABILITY` | 1 |
| `cap_add_CAP_${ORACLE_CAPABILITY-SYS_PTRACE}` | 1 |
| `cap_add_CAP_${ORACLE_CAPABILITY:-SYS_PTRACE}` | 1 |
| `cap_add_CAP_${ORACLE_CAPABILITY}` | 1 |
| `cap_drop_CHOWN` | 4 |
| `cap_drop_MKNOD` | 4 |
| `cap_drop_NET_ADMIN` | 1 |
| `cap_drop_NET_RAW` | 1 |
| `cap_drop_SYS_ADMIN` | 1 |
| `cap_drop_SYS_PTRACE` | 1 |
| `unprivileged_port` | 7 |

## Invalid Inputs

| Outcome | Cases |
|---|---|
| accepted with traits | 15 |
| rejected with error | 3 |
