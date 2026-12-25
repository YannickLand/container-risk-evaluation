# Platform Files: Key Occurrences (M3.1b, M3.1c)

Aggregate figures for the platform files (confidential; no file, service, or image names). The evaluated image is `thesis-factsheet-example:c4936bd`; the scripts are those of the held-out run with the platform files in place of the public corpus. Every file counts as a headline file; rows that repeat the same files are marked.


Occurrences are counted statically from the YAML (first document; anchors resolved by the parser; the tool is not involved). `Files` counts files containing the key, `Services` counts services with the key (for volume and port variants, entries; for features, services or one per file), `Repositories` counts repositories with at least one occurrence. The verdict column is the outcome of the frozen trait oracle for that key (`results/m31b_summary.md`); it is a key-level class, and per-variant verdicts are in the deviation catalogue.

## Headline sample (at most ten files per repository)

Files 83 (YAML not parsed: 0), repositories 1, services 200.

| Key | Files | Services or entries | Repositories | Fixtures (exact) | Verdict class |
|---|---|---|---|---|---|
| feature: interpolation | 4/83 (4.8%) | 4 | 1/1 (100.0%) | 0/25 | critical setting missed through the indirection |
| service: cap_add | 9/83 (10.8%) | 12 | 1/1 (100.0%) | 206/209 | partly correct |
| service: cap_drop | 14/83 (16.9%) | 38 | 1/1 (100.0%) | 9/17 | partly correct |
| service: depends_on | 27/83 (32.5%) | 85 | 1/1 (100.0%) | 4/4 | all fixtures correct |
| service: devices | 2/83 (2.4%) | 2 | 1/1 (100.0%) | 3/4 | partly correct |
| service: expose | 9/83 (10.8%) | 17 | 1/1 (100.0%) | 6/7 | partly correct |
| service: image | 83/83 (100.0%) | 200 | 1/1 (100.0%) | 6/6 | all fixtures correct |
| service: network_mode | 4/83 (4.8%) | 4 | 1/1 (100.0%) | 2/13 | partly correct |
| service: networks | 69/83 (83.1%) | 179 | 1/1 (100.0%) | 28/34 | partly correct |
| service: pid | 5/83 (6.0%) | 7 | 1/1 (100.0%) | 1/1 | all fixtures correct |
| service: ports | 32/83 (38.6%) | 35 | 1/1 (100.0%) | 12/19 | partly correct |
| service: privileged | 6/83 (7.2%) | 6 | 1/1 (100.0%) | 0/2 | no fixture correct |
| service: read_only | 7/83 (8.4%) | 11 | 1/1 (100.0%) | 2/2 | all fixtures correct |
| service: security_opt | 6/83 (7.2%) | 9 | 1/1 (100.0%) | 6/6 | ignored by design (no trait expected) |
| service: sysctls | 2/83 (2.4%) | 2 | 1/1 (100.0%) | 2/2 | ignored by design (no trait expected) |
| service: tmpfs | 2/83 (2.4%) | 2 | 1/1 (100.0%) | 2/2 | ignored by design (no trait expected) |
| service: user | 10/83 (12.0%) | 13 | 1/1 (100.0%) | 2/2 | all fixtures correct |
| service: volumes | 81/83 (97.6%) | 173 | 1/1 (100.0%) | 22/30 | partly correct |
| top-level: networks | 69/83 (83.1%) | 69 | 1/1 (100.0%) | 28/34 | partly correct |
| top-level: volumes | 28/83 (33.7%) | 28 | 1/1 (100.0%) | 22/30 | partly correct |
| variant: cap_drop: ALL | 14/83 (16.9%) | 38 | 1/1 (100.0%) |  |  |
| variant: image: tag | 83/83 (100.0%) | 200 | 1/1 (100.0%) |  |  |
| variant: network_mode: host | 4/83 (4.8%) | 4 | 1/1 (100.0%) |  |  |
| variant: networks: list | 57/83 (68.7%) | 155 | 1/1 (100.0%) |  |  |
| variant: networks: map | 13/83 (15.7%) | 24 | 1/1 (100.0%) |  |  |
| variant: pid: host | 5/83 (6.0%) | 7 | 1/1 (100.0%) |  |  |
| variant: ports: privileged port | 4/83 (4.8%) | 5 | 1/1 (100.0%) |  |  |
| variant: ports: protocol udp | 2/83 (2.4%) | 2 | 1/1 (100.0%) |  |  |
| variant: ports: range | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: ports: short syntax | 32/83 (38.6%) | 42 | 1/1 (100.0%) |  |  |
| variant: ports: unparsed form | 8/83 (9.6%) | 12 | 1/1 (100.0%) |  |  |
| variant: privileged: False | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: privileged: True | 5/83 (6.0%) | 5 | 1/1 (100.0%) |  |  |
| variant: top-level networks: driver bridge | 31/83 (37.3%) | 38 | 1/1 (100.0%) |  |  |
| variant: top-level networks: external | 66/83 (79.5%) | 97 | 1/1 (100.0%) |  |  |
| variant: top-level networks: internal | 2/83 (2.4%) | 2 | 1/1 (100.0%) |  |  |
| variant: top-level networks: ipam | 2/83 (2.4%) | 2 | 1/1 (100.0%) |  |  |
| variant: top-level volumes: driver local | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: top-level volumes: driver_opts | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: top-level volumes: external | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: volumes: absolute bind | 12/83 (14.5%) | 13 | 1/1 (100.0%) |  |  |
| variant: volumes: long syntax (bind) | 2/83 (2.4%) | 4 | 1/1 (100.0%) |  |  |
| variant: volumes: long syntax (volume) | 3/83 (3.6%) | 5 | 1/1 (100.0%) |  |  |
| variant: volumes: named volume | 25/83 (30.1%) | 63 | 1/1 (100.0%) |  |  |
| variant: volumes: relative bind | 76/83 (91.6%) | 362 | 1/1 (100.0%) |  |  |
| variant: volumes: short syntax | 81/83 (97.6%) | 434 | 1/1 (100.0%) |  |  |

Keys of the fixed key list without an occurrence: anchors, cgroup, cgroup_parent, configs, env_file, extends, extension fields, extra_hosts, include, ipc, merge keys, profiles, secrets, userns_mode, uts, volumes_from.

Occurrence-weighted coverage (service-level and top-level occurrences of the fixed key list, by key-level class; `depends_on`, which is not in the key list, and the feature rows are excluded):

| Verdict class | Occurrences |
|---|---|
| partly correct | 557/807 (69.0%) |
| all fixtures correct | 231/807 (28.6%) |
| ignored by design (no trait expected) | 13/807 (1.6%) |
| no fixture correct | 6/807 (0.7%) |

## All fetched files

Files 83 (YAML not parsed: 0), repositories 1, services 200.

| Key | Files | Services or entries | Repositories | Fixtures (exact) | Verdict class |
|---|---|---|---|---|---|
| feature: interpolation | 4/83 (4.8%) | 4 | 1/1 (100.0%) | 0/25 | critical setting missed through the indirection |
| service: cap_add | 9/83 (10.8%) | 12 | 1/1 (100.0%) | 206/209 | partly correct |
| service: cap_drop | 14/83 (16.9%) | 38 | 1/1 (100.0%) | 9/17 | partly correct |
| service: depends_on | 27/83 (32.5%) | 85 | 1/1 (100.0%) | 4/4 | all fixtures correct |
| service: devices | 2/83 (2.4%) | 2 | 1/1 (100.0%) | 3/4 | partly correct |
| service: expose | 9/83 (10.8%) | 17 | 1/1 (100.0%) | 6/7 | partly correct |
| service: image | 83/83 (100.0%) | 200 | 1/1 (100.0%) | 6/6 | all fixtures correct |
| service: network_mode | 4/83 (4.8%) | 4 | 1/1 (100.0%) | 2/13 | partly correct |
| service: networks | 69/83 (83.1%) | 179 | 1/1 (100.0%) | 28/34 | partly correct |
| service: pid | 5/83 (6.0%) | 7 | 1/1 (100.0%) | 1/1 | all fixtures correct |
| service: ports | 32/83 (38.6%) | 35 | 1/1 (100.0%) | 12/19 | partly correct |
| service: privileged | 6/83 (7.2%) | 6 | 1/1 (100.0%) | 0/2 | no fixture correct |
| service: read_only | 7/83 (8.4%) | 11 | 1/1 (100.0%) | 2/2 | all fixtures correct |
| service: security_opt | 6/83 (7.2%) | 9 | 1/1 (100.0%) | 6/6 | ignored by design (no trait expected) |
| service: sysctls | 2/83 (2.4%) | 2 | 1/1 (100.0%) | 2/2 | ignored by design (no trait expected) |
| service: tmpfs | 2/83 (2.4%) | 2 | 1/1 (100.0%) | 2/2 | ignored by design (no trait expected) |
| service: user | 10/83 (12.0%) | 13 | 1/1 (100.0%) | 2/2 | all fixtures correct |
| service: volumes | 81/83 (97.6%) | 173 | 1/1 (100.0%) | 22/30 | partly correct |
| top-level: networks | 69/83 (83.1%) | 69 | 1/1 (100.0%) | 28/34 | partly correct |
| top-level: volumes | 28/83 (33.7%) | 28 | 1/1 (100.0%) | 22/30 | partly correct |
| variant: cap_drop: ALL | 14/83 (16.9%) | 38 | 1/1 (100.0%) |  |  |
| variant: image: tag | 83/83 (100.0%) | 200 | 1/1 (100.0%) |  |  |
| variant: network_mode: host | 4/83 (4.8%) | 4 | 1/1 (100.0%) |  |  |
| variant: networks: list | 57/83 (68.7%) | 155 | 1/1 (100.0%) |  |  |
| variant: networks: map | 13/83 (15.7%) | 24 | 1/1 (100.0%) |  |  |
| variant: pid: host | 5/83 (6.0%) | 7 | 1/1 (100.0%) |  |  |
| variant: ports: privileged port | 4/83 (4.8%) | 5 | 1/1 (100.0%) |  |  |
| variant: ports: protocol udp | 2/83 (2.4%) | 2 | 1/1 (100.0%) |  |  |
| variant: ports: range | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: ports: short syntax | 32/83 (38.6%) | 42 | 1/1 (100.0%) |  |  |
| variant: ports: unparsed form | 8/83 (9.6%) | 12 | 1/1 (100.0%) |  |  |
| variant: privileged: False | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: privileged: True | 5/83 (6.0%) | 5 | 1/1 (100.0%) |  |  |
| variant: top-level networks: driver bridge | 31/83 (37.3%) | 38 | 1/1 (100.0%) |  |  |
| variant: top-level networks: external | 66/83 (79.5%) | 97 | 1/1 (100.0%) |  |  |
| variant: top-level networks: internal | 2/83 (2.4%) | 2 | 1/1 (100.0%) |  |  |
| variant: top-level networks: ipam | 2/83 (2.4%) | 2 | 1/1 (100.0%) |  |  |
| variant: top-level volumes: driver local | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: top-level volumes: driver_opts | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: top-level volumes: external | 1/83 (1.2%) | 1 | 1/1 (100.0%) |  |  |
| variant: volumes: absolute bind | 12/83 (14.5%) | 13 | 1/1 (100.0%) |  |  |
| variant: volumes: long syntax (bind) | 2/83 (2.4%) | 4 | 1/1 (100.0%) |  |  |
| variant: volumes: long syntax (volume) | 3/83 (3.6%) | 5 | 1/1 (100.0%) |  |  |
| variant: volumes: named volume | 25/83 (30.1%) | 63 | 1/1 (100.0%) |  |  |
| variant: volumes: relative bind | 76/83 (91.6%) | 362 | 1/1 (100.0%) |  |  |
| variant: volumes: short syntax | 81/83 (97.6%) | 434 | 1/1 (100.0%) |  |  |

Keys of the fixed key list without an occurrence: anchors, cgroup, cgroup_parent, configs, env_file, extends, extension fields, extra_hosts, include, ipc, merge keys, profiles, secrets, userns_mode, uts, volumes_from.

Occurrence-weighted coverage (service-level and top-level occurrences of the fixed key list, by key-level class; `depends_on`, which is not in the key list, and the feature rows are excluded):

| Verdict class | Occurrences |
|---|---|
| partly correct | 557/807 (69.0%) |
| all fixtures correct | 231/807 (28.6%) |
| ignored by design (no trait expected) | 13/807 (1.6%) |
| no fixture correct | 6/807 (0.7%) |
