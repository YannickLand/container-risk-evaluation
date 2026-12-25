# M3.1b Key Occurrences and Per-Key Verdict (development set, pilot)

Occurrences are counted statically from the YAML (first document; anchors resolved by the parser; the tool is not involved). `Files` counts files containing the key, `Services` counts services with the key (for volume and port variants, entries; for features, services or one per file), `Repositories` counts repositories with at least one occurrence. The verdict column is the outcome of the frozen trait oracle for that key (`results/m31b_summary.md`); it is a key-level class, and per-variant verdicts are in the deviation catalogue.

## Headline sample (at most ten files per repository)

Files 63 (YAML not parsed: 0), repositories 20, services 434.

| Key | Files | Services or entries | Repositories | Fixtures (exact) | Verdict class |
|---|---|---|---|---|---|
| feature: anchors | 8/63 (12.7%) | 8 | 6/20 (30.0%) | 5/6 | critical setting partly detected through the indirection |
| feature: build | 24/63 (38.1%) | 73 | 15/20 (75.0%) |  |  |
| feature: env_file | 2/63 (3.2%) | 3 | 2/20 (10.0%) |  |  |
| feature: extension fields | 8/63 (12.7%) | 8 | 6/20 (30.0%) | 10/10 | critical setting detected through the indirection |
| feature: include | 1/63 (1.6%) | 1 | 1/20 (5.0%) | 0/13 | critical setting missed through the indirection |
| feature: interpolation | 32/63 (50.8%) | 32 | 15/20 (75.0%) | 0/25 | critical setting missed through the indirection |
| feature: merge keys | 8/63 (12.7%) | 8 | 6/20 (30.0%) | 5/5 | critical setting detected through the indirection |
| feature: profiles | 3/63 (4.8%) | 5 | 3/20 (15.0%) | 10/10 | critical setting detected through the indirection; inactive configuration reported (5 fixtures) |
| service: cap_add | 2/63 (3.2%) | 4 | 2/20 (10.0%) | 206/209 | partly correct |
| service: depends_on | 36/63 (57.1%) | 258 | 16/20 (80.0%) | 4/4 | all fixtures correct |
| service: devices | 2/63 (3.2%) | 3 | 1/20 (5.0%) | 3/4 | partly correct |
| service: expose | 5/63 (7.9%) | 26 | 4/20 (20.0%) | 6/7 | partly correct |
| service: extra_hosts | 9/63 (14.3%) | 14 | 3/20 (15.0%) | 6/6 | ignored by design (no trait expected) |
| service: image | 44/63 (69.8%) | 374 | 17/20 (85.0%) | 6/6 | all fixtures correct |
| service: network_mode | 2/63 (3.2%) | 2 | 2/20 (10.0%) | 2/13 | partly correct |
| service: networks | 35/63 (55.6%) | 336 | 12/20 (60.0%) | 28/34 | partly correct |
| service: pid | 3/63 (4.8%) | 6 | 1/20 (5.0%) | 1/1 | all fixtures correct |
| service: ports | 54/63 (85.7%) | 307 | 18/20 (90.0%) | 12/19 | partly correct |
| service: privileged | 5/63 (7.9%) | 5 | 2/20 (10.0%) | 0/2 | no fixture correct |
| service: read_only | 9/63 (14.3%) | 175 | 2/20 (10.0%) | 2/2 | all fixtures correct |
| service: security_opt | 9/63 (14.3%) | 175 | 2/20 (10.0%) | 6/6 | ignored by design (no trait expected) |
| service: tmpfs | 8/63 (12.7%) | 34 | 1/20 (5.0%) | 2/2 | ignored by design (no trait expected) |
| service: user | 13/63 (20.6%) | 170 | 5/20 (25.0%) | 2/2 | all fixtures correct |
| service: volumes | 47/63 (74.6%) | 317 | 18/20 (90.0%) | 22/30 | partly correct |
| top-level: networks | 32/63 (50.8%) | 32 | 12/20 (60.0%) | 28/34 | partly correct |
| top-level: volumes | 29/63 (46.0%) | 29 | 15/20 (75.0%) | 22/30 | partly correct |
| variant: image: digest | 1/63 (1.6%) | 11 | 1/20 (5.0%) |  |  |
| variant: image: tag | 39/63 (61.9%) | 340 | 16/20 (80.0%) |  |  |
| variant: image: untagged | 6/63 (9.5%) | 23 | 5/20 (25.0%) |  |  |
| variant: network_mode: host | 2/63 (3.2%) | 2 | 2/20 (10.0%) |  |  |
| variant: networks: list | 16/63 (25.4%) | 122 | 7/20 (35.0%) |  |  |
| variant: networks: map | 21/63 (33.3%) | 214 | 8/20 (40.0%) |  |  |
| variant: pid: host | 3/63 (4.8%) | 6 | 1/20 (5.0%) |  |  |
| variant: ports: host address | 17/63 (27.0%) | 151 | 7/20 (35.0%) |  |  |
| variant: ports: interpolated | 11/63 (17.5%) | 33 | 9/20 (45.0%) |  |  |
| variant: ports: long syntax | 8/63 (12.7%) | 143 | 1/20 (5.0%) |  |  |
| variant: ports: privileged port | 6/63 (9.5%) | 15 | 4/20 (20.0%) |  |  |
| variant: ports: protocol udp | 3/63 (4.8%) | 11 | 3/20 (15.0%) |  |  |
| variant: ports: range | 1/63 (1.6%) | 3 | 1/20 (5.0%) |  |  |
| variant: ports: short syntax | 46/63 (73.0%) | 190 | 18/20 (90.0%) |  |  |
| variant: privileged: True | 5/63 (7.9%) | 5 | 2/20 (10.0%) |  |  |
| variant: top-level networks: driver bridge | 24/63 (38.1%) | 27 | 10/20 (50.0%) |  |  |
| variant: top-level networks: external | 5/63 (7.9%) | 5 | 2/20 (10.0%) |  |  |
| variant: top-level networks: ipam | 3/63 (4.8%) | 5 | 3/20 (15.0%) |  |  |
| variant: top-level volumes: driver local | 3/63 (4.8%) | 6 | 3/20 (15.0%) |  |  |
| variant: top-level volumes: driver_opts | 1/63 (1.6%) | 1 | 1/20 (5.0%) |  |  |
| variant: volumes: absolute bind | 14/63 (22.2%) | 277 | 4/20 (20.0%) |  |  |
| variant: volumes: interpolated source | 3/63 (4.8%) | 5 | 2/20 (10.0%) |  |  |
| variant: volumes: long syntax (bind) | 10/63 (15.9%) | 271 | 2/20 (10.0%) |  |  |
| variant: volumes: long syntax (volume) | 8/63 (12.7%) | 232 | 1/20 (5.0%) |  |  |
| variant: volumes: long syntax with bind options | 8/63 (12.7%) | 269 | 1/20 (5.0%) |  |  |
| variant: volumes: named volume | 20/63 (31.7%) | 72 | 14/20 (70.0%) |  |  |
| variant: volumes: read-only | 20/63 (31.7%) | 386 | 8/20 (40.0%) |  |  |
| variant: volumes: relative bind | 28/63 (44.4%) | 201 | 11/20 (55.0%) |  |  |
| variant: volumes: short syntax | 37/63 (58.7%) | 284 | 17/20 (85.0%) |  |  |

Keys of the fixed key list without an occurrence: cap_drop, cgroup, cgroup_parent, configs, extends, ipc, secrets, sysctls, userns_mode, uts, volumes_from.

Occurrence-weighted coverage (service-level and top-level occurrences of the fixed key list, by key-level class; `depends_on`, which is not in the key list, and the feature rows are excluded):

| Verdict class | Occurrences |
|---|---|
| partly correct | 1056/2009 (52.6%) |
| all fixtures correct | 725/2009 (36.1%) |
| ignored by design (no trait expected) | 223/2009 (11.1%) |
| no fixture correct | 5/2009 (0.2%) |

## All fetched files

Files 162 (YAML not parsed: 0), repositories 20, services 841.

| Key | Files | Services or entries | Repositories | Fixtures (exact) | Verdict class |
|---|---|---|---|---|---|
| feature: anchors | 16/162 (9.9%) | 16 | 7/20 (35.0%) | 5/6 | critical setting partly detected through the indirection |
| feature: build | 29/162 (17.9%) | 81 | 16/20 (80.0%) |  |  |
| feature: env_file | 3/162 (1.9%) | 12 | 3/20 (15.0%) |  |  |
| feature: extension fields | 16/162 (9.9%) | 16 | 7/20 (35.0%) | 10/10 | critical setting detected through the indirection |
| feature: include | 2/162 (1.2%) | 2 | 1/20 (5.0%) | 0/13 | critical setting missed through the indirection |
| feature: interpolation | 60/162 (37.0%) | 60 | 15/20 (75.0%) | 0/25 | critical setting missed through the indirection |
| feature: merge keys | 8/162 (4.9%) | 8 | 6/20 (30.0%) | 5/5 | critical setting detected through the indirection |
| feature: profiles | 3/162 (1.9%) | 5 | 3/20 (15.0%) | 10/10 | critical setting detected through the indirection; inactive configuration reported (5 fixtures) |
| service: cap_add | 2/162 (1.2%) | 4 | 2/20 (10.0%) | 206/209 | partly correct |
| service: depends_on | 71/162 (43.8%) | 500 | 16/20 (80.0%) | 4/4 | all fixtures correct |
| service: devices | 2/162 (1.2%) | 3 | 1/20 (5.0%) | 3/4 | partly correct |
| service: expose | 5/162 (3.1%) | 26 | 4/20 (20.0%) | 6/7 | partly correct |
| service: extra_hosts | 11/162 (6.8%) | 16 | 3/20 (15.0%) | 6/6 | ignored by design (no trait expected) |
| service: image | 110/162 (67.9%) | 738 | 17/20 (85.0%) | 6/6 | all fixtures correct |
| service: network_mode | 2/162 (1.2%) | 2 | 2/20 (10.0%) | 2/13 | partly correct |
| service: networks | 91/162 (56.2%) | 661 | 12/20 (60.0%) | 28/34 | partly correct |
| service: pid | 4/162 (2.5%) | 8 | 1/20 (5.0%) | 1/1 | all fixtures correct |
| service: ports | 117/162 (72.2%) | 584 | 18/20 (90.0%) | 12/19 | partly correct |
| service: privileged | 6/162 (3.7%) | 6 | 2/20 (10.0%) | 0/2 | no fixture correct |
| service: read_only | 20/162 (12.3%) | 375 | 2/20 (10.0%) | 2/2 | all fixtures correct |
| service: security_opt | 20/162 (12.3%) | 375 | 2/20 (10.0%) | 6/6 | ignored by design (no trait expected) |
| service: tmpfs | 18/162 (11.1%) | 62 | 1/20 (5.0%) | 2/2 | ignored by design (no trait expected) |
| service: user | 25/162 (15.4%) | 358 | 6/20 (30.0%) | 2/2 | all fixtures correct |
| service: volumes | 105/162 (64.8%) | 618 | 18/20 (90.0%) | 22/30 | partly correct |
| top-level: networks | 87/162 (53.7%) | 87 | 12/20 (60.0%) | 28/34 | partly correct |
| top-level: volumes | 74/162 (45.7%) | 74 | 15/20 (75.0%) | 22/30 | partly correct |
| variant: image: digest | 1/162 (0.6%) | 11 | 1/20 (5.0%) |  |  |
| variant: image: tag | 94/162 (58.0%) | 686 | 16/20 (80.0%) |  |  |
| variant: image: untagged | 24/162 (14.8%) | 41 | 5/20 (25.0%) |  |  |
| variant: network_mode: host | 2/162 (1.2%) | 2 | 2/20 (10.0%) |  |  |
| variant: networks: list | 22/162 (13.6%) | 165 | 9/20 (45.0%) |  |  |
| variant: networks: map | 71/162 (43.8%) | 496 | 8/20 (40.0%) |  |  |
| variant: pid: host | 4/162 (2.5%) | 8 | 1/20 (5.0%) |  |  |
| variant: ports: host address | 29/162 (17.9%) | 303 | 7/20 (35.0%) |  |  |
| variant: ports: interpolated | 14/162 (8.6%) | 46 | 10/20 (50.0%) |  |  |
| variant: ports: long syntax | 18/162 (11.1%) | 304 | 1/20 (5.0%) |  |  |
| variant: ports: privileged port | 12/162 (7.4%) | 21 | 5/20 (25.0%) |  |  |
| variant: ports: protocol udp | 3/162 (1.9%) | 11 | 3/20 (15.0%) |  |  |
| variant: ports: range | 1/162 (0.6%) | 3 | 1/20 (5.0%) |  |  |
| variant: ports: short syntax | 99/162 (61.1%) | 321 | 18/20 (90.0%) |  |  |
| variant: ports: unparsed form | 1/162 (0.6%) | 1 | 1/20 (5.0%) |  |  |
| variant: privileged: True | 6/162 (3.7%) | 6 | 2/20 (10.0%) |  |  |
| variant: top-level networks: driver bridge | 46/162 (28.4%) | 49 | 10/20 (50.0%) |  |  |
| variant: top-level networks: external | 36/162 (22.2%) | 36 | 2/20 (10.0%) |  |  |
| variant: top-level networks: ipam | 6/162 (3.7%) | 8 | 4/20 (20.0%) |  |  |
| variant: top-level volumes: driver local | 5/162 (3.1%) | 11 | 4/20 (20.0%) |  |  |
| variant: top-level volumes: driver_opts | 1/162 (0.6%) | 1 | 1/20 (5.0%) |  |  |
| variant: volumes: absolute bind | 28/162 (17.3%) | 561 | 5/20 (25.0%) |  |  |
| variant: volumes: interpolated source | 3/162 (1.9%) | 5 | 2/20 (10.0%) |  |  |
| variant: volumes: long syntax (bind) | 20/162 (12.3%) | 542 | 2/20 (10.0%) |  |  |
| variant: volumes: long syntax (volume) | 18/162 (11.1%) | 456 | 1/20 (5.0%) |  |  |
| variant: volumes: long syntax with bind options | 18/162 (11.1%) | 540 | 1/20 (5.0%) |  |  |
| variant: volumes: named volume | 56/162 (34.6%) | 153 | 14/20 (70.0%) |  |  |
| variant: volumes: read-only | 37/162 (22.8%) | 767 | 9/20 (45.0%) |  |  |
| variant: volumes: relative bind | 46/162 (28.4%) | 265 | 11/20 (55.0%) |  |  |
| variant: volumes: short syntax | 85/162 (52.5%) | 442 | 17/20 (85.0%) |  |  |

Keys of the fixed key list without an occurrence: cap_drop, cgroup, cgroup_parent, configs, extends, ipc, secrets, sysctls, userns_mode, uts, volumes_from.

Occurrence-weighted coverage (service-level and top-level occurrences of the fixed key list, by key-level class; `depends_on`, which is not in the key list, and the feature rows are excluded):

| Verdict class | Occurrences |
|---|---|
| partly correct | 2059/3997 (51.5%) |
| all fixtures correct | 1479/3997 (37.0%) |
| ignored by design (no trait expected) | 453/3997 (11.3%) |
| no fixture correct | 6/3997 (0.2%) |
