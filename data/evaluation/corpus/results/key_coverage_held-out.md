# M3.1b Key Occurrences and Per-Key Verdict (held-out set)

Occurrences are counted statically from the YAML (first document; anchors resolved by the parser; the tool is not involved). `Files` counts files containing the key, `Services` counts services with the key (for volume and port variants, entries; for features, services or one per file), `Repositories` counts repositories with at least one occurrence. The verdict column is the outcome of the frozen trait oracle for that key (`results/m31b_summary.md`); it is a key-level class, and per-variant verdicts are in the deviation catalogue.

## Headline sample (at most ten files per repository)

Files 80 (YAML not parsed: 3), repositories 40, services 419.

| Key | Files | Services or entries | Repositories | Fixtures (exact) | Verdict class |
|---|---|---|---|---|---|
| feature: anchors | 13/80 (16.2%) | 13 | 6/40 (15.0%) | 5/6 | critical setting partly detected through the indirection |
| feature: build | 38/80 (47.5%) | 91 | 29/40 (72.5%) |  |  |
| feature: env_file | 13/80 (16.2%) | 16 | 8/40 (20.0%) |  |  |
| feature: extends | 7/80 (8.8%) | 127 | 2/40 (5.0%) | 0/11 | critical setting missed through the indirection |
| feature: extension fields | 13/80 (16.2%) | 13 | 6/40 (15.0%) | 10/10 | critical setting detected through the indirection |
| feature: include | 1/80 (1.2%) | 1 | 1/40 (2.5%) | 0/13 | critical setting missed through the indirection |
| feature: interpolation | 41/80 (51.2%) | 41 | 23/40 (57.5%) | 0/25 | critical setting missed through the indirection |
| feature: merge keys | 13/80 (16.2%) | 13 | 6/40 (15.0%) | 5/5 | critical setting detected through the indirection |
| feature: profiles | 10/80 (12.5%) | 41 | 9/40 (22.5%) | 10/10 | critical setting detected through the indirection; inactive configuration reported (5 fixtures) |
| service: cap_add | 7/80 (8.8%) | 9 | 6/40 (15.0%) | 206/209 | partly correct |
| service: cap_drop | 7/80 (8.8%) | 16 | 7/40 (17.5%) | 9/17 | partly correct |
| service: depends_on | 38/80 (47.5%) | 176 | 24/40 (60.0%) | 4/4 | all fixtures correct |
| service: devices | 1/80 (1.2%) | 1 | 1/40 (2.5%) | 3/4 | partly correct |
| service: expose | 1/80 (1.2%) | 1 | 1/40 (2.5%) | 6/7 | partly correct |
| service: extra_hosts | 1/80 (1.2%) | 1 | 1/40 (2.5%) | 6/6 | ignored by design (no trait expected) |
| service: image | 62/80 (77.5%) | 230 | 33/40 (82.5%) | 6/6 | all fixtures correct |
| service: ipc | 1/80 (1.2%) | 1 | 1/40 (2.5%) | 2/2 | ignored by design (no trait expected) |
| service: network_mode | 8/80 (10.0%) | 9 | 6/40 (15.0%) | 2/13 | partly correct |
| service: networks | 24/80 (30.0%) | 90 | 14/40 (35.0%) | 28/34 | partly correct |
| service: ports | 58/80 (72.5%) | 189 | 36/40 (90.0%) | 12/19 | partly correct |
| service: privileged | 2/80 (2.5%) | 2 | 2/40 (5.0%) | 0/2 | no fixture correct |
| service: read_only | 4/80 (5.0%) | 5 | 4/40 (10.0%) | 2/2 | all fixtures correct |
| service: secrets | 1/80 (1.2%) | 1 | 1/40 (2.5%) | 9/9 | ignored by design (no trait expected) |
| service: security_opt | 8/80 (10.0%) | 13 | 8/40 (20.0%) | 6/6 | ignored by design (no trait expected) |
| service: sysctls | 1/80 (1.2%) | 1 | 1/40 (2.5%) | 2/2 | ignored by design (no trait expected) |
| service: tmpfs | 3/80 (3.8%) | 4 | 3/40 (7.5%) | 2/2 | ignored by design (no trait expected) |
| service: user | 6/80 (7.5%) | 7 | 6/40 (15.0%) | 2/2 | all fixtures correct |
| service: volumes | 66/80 (82.5%) | 219 | 37/40 (92.5%) | 22/30 | partly correct |
| top-level: networks | 21/80 (26.2%) | 21 | 13/40 (32.5%) | 28/34 | partly correct |
| top-level: secrets | 1/80 (1.2%) | 1 | 1/40 (2.5%) | 9/9 | ignored by design (no trait expected) |
| top-level: volumes | 43/80 (53.8%) | 43 | 24/40 (60.0%) | 22/30 | partly correct |
| variant: cap_drop: ALL | 7/80 (8.8%) | 16 | 7/40 (17.5%) |  |  |
| variant: image: digest | 2/80 (2.5%) | 9 | 2/40 (5.0%) |  |  |
| variant: image: tag | 61/80 (76.2%) | 215 | 33/40 (82.5%) |  |  |
| variant: image: untagged | 4/80 (5.0%) | 6 | 4/40 (10.0%) |  |  |
| variant: ipc: host | 1/80 (1.2%) | 1 | 1/40 (2.5%) |  |  |
| variant: network_mode: bridge | 1/80 (1.2%) | 1 | 1/40 (2.5%) |  |  |
| variant: network_mode: host | 6/80 (7.5%) | 7 | 5/40 (12.5%) |  |  |
| variant: network_mode: service | 1/80 (1.2%) | 1 | 1/40 (2.5%) |  |  |
| variant: networks: list | 22/80 (27.5%) | 76 | 12/40 (30.0%) |  |  |
| variant: networks: map | 4/80 (5.0%) | 14 | 4/40 (10.0%) |  |  |
| variant: ports: host address | 18/80 (22.5%) | 75 | 11/40 (27.5%) |  |  |
| variant: ports: interpolated | 8/80 (10.0%) | 45 | 8/40 (20.0%) |  |  |
| variant: ports: privileged port | 6/80 (7.5%) | 9 | 6/40 (15.0%) |  |  |
| variant: ports: protocol udp | 4/80 (5.0%) | 6 | 3/40 (7.5%) |  |  |
| variant: ports: short syntax | 58/80 (72.5%) | 251 | 36/40 (90.0%) |  |  |
| variant: privileged: True | 2/80 (2.5%) | 2 | 2/40 (5.0%) |  |  |
| variant: top-level networks: driver bridge | 11/80 (13.8%) | 13 | 10/40 (25.0%) |  |  |
| variant: top-level networks: driver_opts | 1/80 (1.2%) | 1 | 1/40 (2.5%) |  |  |
| variant: top-level networks: external | 6/80 (7.5%) | 6 | 3/40 (7.5%) |  |  |
| variant: top-level networks: internal | 3/80 (3.8%) | 3 | 3/40 (7.5%) |  |  |
| variant: top-level networks: ipam | 3/80 (3.8%) | 4 | 3/40 (7.5%) |  |  |
| variant: volumes: absolute bind | 8/80 (10.0%) | 15 | 4/40 (10.0%) |  |  |
| variant: volumes: interpolated source | 2/80 (2.5%) | 7 | 2/40 (5.0%) |  |  |
| variant: volumes: named volume | 38/80 (47.5%) | 129 | 24/40 (60.0%) |  |  |
| variant: volumes: read-only | 43/80 (53.8%) | 171 | 23/40 (57.5%) |  |  |
| variant: volumes: relative bind | 57/80 (71.2%) | 210 | 34/40 (85.0%) |  |  |
| variant: volumes: short syntax | 66/80 (82.5%) | 361 | 37/40 (92.5%) |  |  |

Keys of the fixed key list without an occurrence: cgroup, cgroup_parent, configs, pid, userns_mode, uts, volumes_from.

Occurrence-weighted coverage (service-level and top-level occurrences of the fixed key list, by key-level class; `depends_on`, which is not in the key list, and the feature rows are excluded):

| Verdict class | Occurrences |
|---|---|
| partly correct | 598/864 (69.2%) |
| all fixtures correct | 242/864 (28.0%) |
| ignored by design (no trait expected) | 22/864 (2.5%) |
| no fixture correct | 2/864 (0.2%) |

## All fetched files

Files 86 (YAML not parsed: 3), repositories 40, services 437.

| Key | Files | Services or entries | Repositories | Fixtures (exact) | Verdict class |
|---|---|---|---|---|---|
| feature: anchors | 14/86 (16.3%) | 14 | 6/40 (15.0%) | 5/6 | critical setting partly detected through the indirection |
| feature: build | 38/86 (44.2%) | 91 | 29/40 (72.5%) |  |  |
| feature: env_file | 15/86 (17.4%) | 21 | 8/40 (20.0%) |  |  |
| feature: extends | 7/86 (8.1%) | 127 | 2/40 (5.0%) | 0/11 | critical setting missed through the indirection |
| feature: extension fields | 14/86 (16.3%) | 14 | 6/40 (15.0%) | 10/10 | critical setting detected through the indirection |
| feature: include | 1/86 (1.2%) | 1 | 1/40 (2.5%) | 0/13 | critical setting missed through the indirection |
| feature: interpolation | 45/86 (52.3%) | 45 | 23/40 (57.5%) | 0/25 | critical setting missed through the indirection |
| feature: merge keys | 14/86 (16.3%) | 14 | 6/40 (15.0%) | 5/5 | critical setting detected through the indirection |
| feature: profiles | 10/86 (11.6%) | 41 | 9/40 (22.5%) | 10/10 | critical setting detected through the indirection; inactive configuration reported (5 fixtures) |
| service: cap_add | 7/86 (8.1%) | 9 | 6/40 (15.0%) | 206/209 | partly correct |
| service: cap_drop | 7/86 (8.1%) | 16 | 7/40 (17.5%) | 9/17 | partly correct |
| service: depends_on | 41/86 (47.7%) | 180 | 24/40 (60.0%) | 4/4 | all fixtures correct |
| service: devices | 1/86 (1.2%) | 1 | 1/40 (2.5%) | 3/4 | partly correct |
| service: expose | 1/86 (1.2%) | 1 | 1/40 (2.5%) | 6/7 | partly correct |
| service: extra_hosts | 1/86 (1.2%) | 1 | 1/40 (2.5%) | 6/6 | ignored by design (no trait expected) |
| service: image | 67/86 (77.9%) | 246 | 33/40 (82.5%) | 6/6 | all fixtures correct |
| service: ipc | 1/86 (1.2%) | 1 | 1/40 (2.5%) | 2/2 | ignored by design (no trait expected) |
| service: network_mode | 9/86 (10.5%) | 15 | 6/40 (15.0%) | 2/13 | partly correct |
| service: networks | 24/86 (27.9%) | 90 | 14/40 (35.0%) | 28/34 | partly correct |
| service: ports | 62/86 (72.1%) | 199 | 36/40 (90.0%) | 12/19 | partly correct |
| service: privileged | 2/86 (2.3%) | 2 | 2/40 (5.0%) | 0/2 | no fixture correct |
| service: read_only | 4/86 (4.7%) | 5 | 4/40 (10.0%) | 2/2 | all fixtures correct |
| service: secrets | 1/86 (1.2%) | 1 | 1/40 (2.5%) | 9/9 | ignored by design (no trait expected) |
| service: security_opt | 8/86 (9.3%) | 13 | 8/40 (20.0%) | 6/6 | ignored by design (no trait expected) |
| service: sysctls | 1/86 (1.2%) | 1 | 1/40 (2.5%) | 2/2 | ignored by design (no trait expected) |
| service: tmpfs | 3/86 (3.5%) | 4 | 3/40 (7.5%) | 2/2 | ignored by design (no trait expected) |
| service: user | 7/86 (8.1%) | 11 | 6/40 (15.0%) | 2/2 | all fixtures correct |
| service: volumes | 72/86 (83.7%) | 235 | 37/40 (92.5%) | 22/30 | partly correct |
| top-level: networks | 21/86 (24.4%) | 21 | 13/40 (32.5%) | 28/34 | partly correct |
| top-level: secrets | 1/86 (1.2%) | 1 | 1/40 (2.5%) | 9/9 | ignored by design (no trait expected) |
| top-level: volumes | 48/86 (55.8%) | 48 | 24/40 (60.0%) | 22/30 | partly correct |
| variant: cap_drop: ALL | 7/86 (8.1%) | 16 | 7/40 (17.5%) |  |  |
| variant: image: digest | 2/86 (2.3%) | 9 | 2/40 (5.0%) |  |  |
| variant: image: tag | 66/86 (76.7%) | 231 | 33/40 (82.5%) |  |  |
| variant: image: untagged | 4/86 (4.7%) | 6 | 4/40 (10.0%) |  |  |
| variant: ipc: host | 1/86 (1.2%) | 1 | 1/40 (2.5%) |  |  |
| variant: network_mode: bridge | 1/86 (1.2%) | 1 | 1/40 (2.5%) |  |  |
| variant: network_mode: host | 7/86 (8.1%) | 13 | 5/40 (12.5%) |  |  |
| variant: network_mode: service | 1/86 (1.2%) | 1 | 1/40 (2.5%) |  |  |
| variant: networks: list | 22/86 (25.6%) | 76 | 12/40 (30.0%) |  |  |
| variant: networks: map | 4/86 (4.7%) | 14 | 4/40 (10.0%) |  |  |
| variant: ports: host address | 22/86 (25.6%) | 86 | 11/40 (27.5%) |  |  |
| variant: ports: interpolated | 8/86 (9.3%) | 45 | 8/40 (20.0%) |  |  |
| variant: ports: privileged port | 6/86 (7.0%) | 9 | 6/40 (15.0%) |  |  |
| variant: ports: protocol udp | 4/86 (4.7%) | 6 | 3/40 (7.5%) |  |  |
| variant: ports: short syntax | 62/86 (72.1%) | 262 | 36/40 (90.0%) |  |  |
| variant: privileged: True | 2/86 (2.3%) | 2 | 2/40 (5.0%) |  |  |
| variant: top-level networks: driver bridge | 11/86 (12.8%) | 13 | 10/40 (25.0%) |  |  |
| variant: top-level networks: driver_opts | 1/86 (1.2%) | 1 | 1/40 (2.5%) |  |  |
| variant: top-level networks: external | 6/86 (7.0%) | 6 | 3/40 (7.5%) |  |  |
| variant: top-level networks: internal | 3/86 (3.5%) | 3 | 3/40 (7.5%) |  |  |
| variant: top-level networks: ipam | 3/86 (3.5%) | 4 | 3/40 (7.5%) |  |  |
| variant: top-level volumes: external | 1/86 (1.2%) | 2 | 1/40 (2.5%) |  |  |
| variant: volumes: absolute bind | 9/86 (10.5%) | 29 | 4/40 (10.0%) |  |  |
| variant: volumes: interpolated source | 3/86 (3.5%) | 10 | 2/40 (5.0%) |  |  |
| variant: volumes: named volume | 43/86 (50.0%) | 137 | 24/40 (60.0%) |  |  |
| variant: volumes: read-only | 47/86 (54.7%) | 189 | 23/40 (57.5%) |  |  |
| variant: volumes: relative bind | 60/86 (69.8%) | 215 | 34/40 (85.0%) |  |  |
| variant: volumes: short syntax | 72/86 (83.7%) | 391 | 37/40 (92.5%) |  |  |

Keys of the fixed key list without an occurrence: cgroup, cgroup_parent, configs, pid, userns_mode, uts, volumes_from.

Occurrence-weighted coverage (service-level and top-level occurrences of the fixed key list, by key-level class; `depends_on`, which is not in the key list, and the feature rows are excluded):

| Verdict class | Occurrences |
|---|---|
| partly correct | 635/921 (68.9%) |
| all fixtures correct | 262/921 (28.4%) |
| ignored by design (no trait expected) | 22/921 (2.4%) |
| no fixture correct | 2/921 (0.2%) |
