# Platform Files: Variants by Occurrence (M3.1b)

Aggregate figures for the platform files (confidential; no file, service, or image names). The evaluated image is `thesis-factsheet-example:c4936bd`; the scripts are those of the held-out run with the platform files in place of the public corpus. Every file counts as a headline file; rows that repeat the same files are marked.


Each occurrence (a service-level entry, a service, or a top-level definition) is assigned to one variant; each variant is mapped to the trait-oracle fixtures that exercise it (rules in `variant_coverage.py`, fixed independently of the corpus results). Verdicts: correct (all mapped fixtures give exactly the expected traits, ignoring the image trait), missing (no mapped fixture exact, traits missed only), wrong (a spurious trait is reported), mixed (some mapped fixtures exact and some not), ignored by design (the oracle expects no trait), no fixture. Occurrences containing interpolation are reported as unresolved interpolation: the tool does not resolve interpolation, so the effective setting is unknown, and the fixture column shows the evasion fixtures for interpolation.

## Headline sample (at most ten files per repository)

Files 83 (YAML not parsed: 0), repositories 1, services 200.

| Key | Variant | Occurrences | Files | Repositories | Fixtures (exact) | Verdict |
|---|---|---|---|---|---|---|
| cap_add | chown | 5 | 5 | 1 | 1/1 | correct |
| cap_add | dac-override | 8 | 8 | 1 | 1/1 | correct |
| cap_add | dac-read-search | 3 | 3 | 1 | 1/1 | correct |
| cap_add | fowner | 3 | 3 | 1 | 1/1 | correct |
| cap_add | fsetid | 3 | 3 | 1 | 1/1 | correct |
| cap_add | ipc-lock | 1 | 1 | 1 | 1/1 | correct |
| cap_add | net-admin | 5 | 3 | 1 | 1/1 | correct |
| cap_add | net-raw | 5 | 3 | 1 | 1/1 | correct |
| cap_add | sys-admin | 4 | 3 | 1 | 1/1 | correct |
| cap_add | sys-chroot | 4 | 3 | 1 | 1/1 | correct |
| cap_add | sys-nice | 1 | 1 | 1 | 1/1 | correct |
| cap_add | sys-ptrace | 4 | 3 | 1 | 1/1 | correct |
| cap_drop | ALL | 38 | 14 | 1 | 3/3 | correct |
| devices | path | 2 | 2 | 1 | 1/1 | correct |
| expose | low port | 5 | 3 | 1 | 1/1 | correct |
| expose | range | 2 | 2 | 1 | 2/2 | correct |
| expose | single port | 28 | 9 | 1 | 2/2 | correct |
| image | interpolated | 1 | 1 | 1 | 1/26 | unresolved interpolation |
| image | registry with port | 199 | 82 | 1 | 1/1 | correct |
| network_mode | host | 4 | 4 | 1 | 0/1 | missing |
| networks | list | 155 | 57 | 1 | 1/1 | correct |
| networks | map | 18 | 10 | 1 | 2/2 | correct |
| networks | map with endpoint attributes | 6 | 3 | 1 | 1/1 | ignored by design |
| networks (top-level) | driver bridge | 125 | 69 | 1 | 1/1 | correct |
| networks (top-level) | external | 97 | 66 | 1 | 2/2 | correct |
| networks (top-level) | internal | 2 | 2 | 1 | 1/1 | correct |
| networks (top-level) | ipam | 2 | 2 | 1 | 1/1 | ignored by design |
| pid | host | 7 | 5 | 1 | 1/1 | correct |
| ports | short, host address (IPv4) | 12 | 8 | 1 | 1/1 | correct |
| ports | short, mapping | 24 | 19 | 1 | 2/2 | correct |
| ports | short, mapping to a low container port | 4 | 3 | 1 | 1/1 | correct |
| ports | short, udp | 2 | 2 | 1 | 1/1 | correct |
| privileged | false | 1 | 1 | 1 | 1/1 | correct |
| privileged | true | 5 | 5 | 1 | 0/1 | missing |
| read_only | true | 11 | 7 | 1 | 1/1 | correct |
| security_opt | any form | 9 | 6 | 1 | 6/6 | ignored by design |
| sysctls | any form | 2 | 2 | 1 | 2/2 | ignored by design |
| tmpfs | any form | 2 | 2 | 1 | 2/2 | ignored by design |
| user | named user | 1 | 1 | 1 | 0/1 | wrong |
| user | numeric non-root user | 4 | 3 | 1 | 1/1 | correct |
| user | root user | 8 | 6 | 1 | 1/1 | correct |
| volumes | long bind, relative | 4 | 2 | 1 | 1/1 | correct |
| volumes | long named volume | 5 | 3 | 1 | 1/1 | correct |
| volumes | short absolute bind | 13 | 12 | 1 | 8/8 | correct |
| volumes | short bind, relative | 358 | 76 | 1 | 0/2 | wrong |
| volumes | short named volume | 63 | 25 | 1 | 2/2 | correct |
| volumes (top-level) | bind-type driver options | 1 | 1 | 1 | 0/2 | missing |
| volumes (top-level) | external | 1 | 1 | 1 | 2/2 | correct |
| volumes (top-level) | plain definition | 53 | 27 | 1 | 1/1 | correct |

Occurrences by verdict (excluding `depends_on`, which is not in the key list):

| Verdict | Occurrences | Repository-weighted share |
|---|---|---|
| correct | 929/1320 (70.4%) | 70.1% |
| wrong | 359/1320 (27.2%) | 27.5% |
| ignored by design | 21/1320 (1.6%) | 1.6% |
| missing | 10/1320 (0.8%) | 0.8% |
| unresolved interpolation | 1/1320 (0.1%) | 0.1% |

Per key:

| Key | Occurrences | Verdicts |
|---|---|---|
| cap_add | 46 | correct 46 |
| cap_drop | 38 | correct 38 |
| devices | 2 | correct 2 |
| expose | 35 | correct 35 |
| image | 200 | correct 199; unresolved interpolation 1 |
| network_mode | 4 | missing 4 |
| networks | 179 | correct 173; ignored by design 6 |
| networks (top-level) | 226 | correct 224; ignored by design 2 |
| pid | 7 | correct 7 |
| ports | 42 | correct 42 |
| privileged | 6 | missing 5; correct 1 |
| read_only | 11 | correct 11 |
| security_opt | 9 | ignored by design 9 |
| sysctls | 2 | ignored by design 2 |
| tmpfs | 2 | ignored by design 2 |
| user | 13 | correct 12; wrong 1 |
| volumes | 443 | wrong 358; correct 85 |
| volumes (top-level) | 55 | correct 54; missing 1 |

## All fetched files

Files 83 (YAML not parsed: 0), repositories 1, services 200.

| Key | Variant | Occurrences | Files | Repositories | Fixtures (exact) | Verdict |
|---|---|---|---|---|---|---|
| cap_add | chown | 5 | 5 | 1 | 1/1 | correct |
| cap_add | dac-override | 8 | 8 | 1 | 1/1 | correct |
| cap_add | dac-read-search | 3 | 3 | 1 | 1/1 | correct |
| cap_add | fowner | 3 | 3 | 1 | 1/1 | correct |
| cap_add | fsetid | 3 | 3 | 1 | 1/1 | correct |
| cap_add | ipc-lock | 1 | 1 | 1 | 1/1 | correct |
| cap_add | net-admin | 5 | 3 | 1 | 1/1 | correct |
| cap_add | net-raw | 5 | 3 | 1 | 1/1 | correct |
| cap_add | sys-admin | 4 | 3 | 1 | 1/1 | correct |
| cap_add | sys-chroot | 4 | 3 | 1 | 1/1 | correct |
| cap_add | sys-nice | 1 | 1 | 1 | 1/1 | correct |
| cap_add | sys-ptrace | 4 | 3 | 1 | 1/1 | correct |
| cap_drop | ALL | 38 | 14 | 1 | 3/3 | correct |
| devices | path | 2 | 2 | 1 | 1/1 | correct |
| expose | low port | 5 | 3 | 1 | 1/1 | correct |
| expose | range | 2 | 2 | 1 | 2/2 | correct |
| expose | single port | 28 | 9 | 1 | 2/2 | correct |
| image | interpolated | 1 | 1 | 1 | 1/26 | unresolved interpolation |
| image | registry with port | 199 | 82 | 1 | 1/1 | correct |
| network_mode | host | 4 | 4 | 1 | 0/1 | missing |
| networks | list | 155 | 57 | 1 | 1/1 | correct |
| networks | map | 18 | 10 | 1 | 2/2 | correct |
| networks | map with endpoint attributes | 6 | 3 | 1 | 1/1 | ignored by design |
| networks (top-level) | driver bridge | 125 | 69 | 1 | 1/1 | correct |
| networks (top-level) | external | 97 | 66 | 1 | 2/2 | correct |
| networks (top-level) | internal | 2 | 2 | 1 | 1/1 | correct |
| networks (top-level) | ipam | 2 | 2 | 1 | 1/1 | ignored by design |
| pid | host | 7 | 5 | 1 | 1/1 | correct |
| ports | short, host address (IPv4) | 12 | 8 | 1 | 1/1 | correct |
| ports | short, mapping | 24 | 19 | 1 | 2/2 | correct |
| ports | short, mapping to a low container port | 4 | 3 | 1 | 1/1 | correct |
| ports | short, udp | 2 | 2 | 1 | 1/1 | correct |
| privileged | false | 1 | 1 | 1 | 1/1 | correct |
| privileged | true | 5 | 5 | 1 | 0/1 | missing |
| read_only | true | 11 | 7 | 1 | 1/1 | correct |
| security_opt | any form | 9 | 6 | 1 | 6/6 | ignored by design |
| sysctls | any form | 2 | 2 | 1 | 2/2 | ignored by design |
| tmpfs | any form | 2 | 2 | 1 | 2/2 | ignored by design |
| user | named user | 1 | 1 | 1 | 0/1 | wrong |
| user | numeric non-root user | 4 | 3 | 1 | 1/1 | correct |
| user | root user | 8 | 6 | 1 | 1/1 | correct |
| volumes | long bind, relative | 4 | 2 | 1 | 1/1 | correct |
| volumes | long named volume | 5 | 3 | 1 | 1/1 | correct |
| volumes | short absolute bind | 13 | 12 | 1 | 8/8 | correct |
| volumes | short bind, relative | 358 | 76 | 1 | 0/2 | wrong |
| volumes | short named volume | 63 | 25 | 1 | 2/2 | correct |
| volumes (top-level) | bind-type driver options | 1 | 1 | 1 | 0/2 | missing |
| volumes (top-level) | external | 1 | 1 | 1 | 2/2 | correct |
| volumes (top-level) | plain definition | 53 | 27 | 1 | 1/1 | correct |

Occurrences by verdict (excluding `depends_on`, which is not in the key list):

| Verdict | Occurrences | Repository-weighted share |
|---|---|---|
| correct | 929/1320 (70.4%) | 70.1% |
| wrong | 359/1320 (27.2%) | 27.5% |
| ignored by design | 21/1320 (1.6%) | 1.6% |
| missing | 10/1320 (0.8%) | 0.8% |
| unresolved interpolation | 1/1320 (0.1%) | 0.1% |

Per key:

| Key | Occurrences | Verdicts |
|---|---|---|
| cap_add | 46 | correct 46 |
| cap_drop | 38 | correct 38 |
| devices | 2 | correct 2 |
| expose | 35 | correct 35 |
| image | 200 | correct 199; unresolved interpolation 1 |
| network_mode | 4 | missing 4 |
| networks | 179 | correct 173; ignored by design 6 |
| networks (top-level) | 226 | correct 224; ignored by design 2 |
| pid | 7 | correct 7 |
| ports | 42 | correct 42 |
| privileged | 6 | missing 5; correct 1 |
| read_only | 11 | correct 11 |
| security_opt | 9 | ignored by design 9 |
| sysctls | 2 | ignored by design 2 |
| tmpfs | 2 | ignored by design 2 |
| user | 13 | correct 12; wrong 1 |
| volumes | 443 | wrong 358; correct 85 |
| volumes (top-level) | 55 | correct 54; missing 1 |
