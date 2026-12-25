# M3.1b by Occurrence: Corpus Variants Joined With Fixture Verdicts (held-out set)

Each occurrence (a service-level entry, a service, or a top-level definition) is assigned to one variant; each variant is mapped to the trait-oracle fixtures that exercise it (rules in `variant_coverage.py`, fixed independently of the corpus results). Verdicts: correct (all mapped fixtures give exactly the expected traits, ignoring the image trait), missing (no mapped fixture exact, traits missed only), wrong (a spurious trait is reported), mixed (some mapped fixtures exact and some not), ignored by design (the oracle expects no trait), no fixture. Occurrences containing interpolation are reported as unresolved interpolation: the tool does not resolve interpolation, so the effective setting is unknown, and the fixture column shows the evasion fixtures for interpolation.

## Headline sample (at most ten files per repository)

Files 80 (YAML not parsed: 3), repositories 40, services 419.

| Key | Variant | Occurrences | Files | Repositories | Fixtures (exact) | Verdict |
|---|---|---|---|---|---|---|
| cap_add | net-admin | 4 | 3 | 3 | 1/1 | correct |
| cap_add | net-bind-service | 1 | 1 | 1 | 1/1 | correct |
| cap_add | net-raw | 4 | 3 | 3 | 1/1 | correct |
| cap_add | sys-nice | 1 | 1 | 1 | 1/1 | correct |
| cap_add | sys-ptrace | 2 | 2 | 1 | 1/1 | correct |
| cap_add | sys-rawio | 1 | 1 | 1 | 1/1 | correct |
| cap_add | sys-resource | 1 | 1 | 1 | 1/1 | correct |
| cap_drop | ALL | 16 | 7 | 7 | 3/3 | correct |
| devices | path | 11 | 1 | 1 | 1/1 | correct |
| expose | single port | 1 | 1 | 1 | 2/2 | correct |
| extra_hosts | any form | 1 | 1 | 1 | 6/6 | ignored by design |
| image | bare name | 2 | 1 | 1 | 1/1 | correct |
| image | digest | 9 | 2 | 2 | 1/1 | correct |
| image | interpolated | 55 | 16 | 7 | 1/26 | unresolved interpolation |
| image | namespace | 2 | 1 | 1 | 1/1 | correct |
| image | registry host | 17 | 15 | 12 | 1/1 | correct |
| image | registry with port | 6 | 2 | 1 | 1/1 | correct |
| image | tag | 139 | 43 | 27 | 1/1 | correct |
| ipc | any form | 1 | 1 | 1 | 2/2 | ignored by design |
| network_mode | bridge or other | 1 | 1 | 1 | 0/1 | missing |
| network_mode | host | 7 | 6 | 5 | 0/1 | missing |
| network_mode | service | 1 | 1 | 1 | 0/1 | missing |
| networks | list | 76 | 22 | 12 | 1/1 | correct |
| networks | map with endpoint attributes | 14 | 4 | 4 | 1/1 | ignored by design |
| networks (top-level) | driver bridge | 23 | 21 | 13 | 1/1 | correct |
| networks (top-level) | driver_opts | 1 | 1 | 1 | 1/1 | ignored by design |
| networks (top-level) | external | 6 | 6 | 3 | 2/2 | correct |
| networks (top-level) | internal | 3 | 3 | 3 | 1/1 | correct |
| networks (top-level) | ipam | 4 | 3 | 3 | 1/1 | ignored by design |
| ports | short, host address (IPv4) | 75 | 18 | 11 | 1/1 | correct |
| ports | short, interpolated | 45 | 8 | 8 | 1/26 | unresolved interpolation |
| ports | short, mapping | 120 | 36 | 24 | 2/2 | correct |
| ports | short, mapping to a low container port | 4 | 4 | 4 | 1/1 | correct |
| ports | short, privileged published port | 4 | 1 | 1 | 2/2 | correct |
| ports | short, udp | 3 | 3 | 2 | 1/1 | correct |
| privileged | true | 2 | 2 | 2 | 0/1 | missing |
| read_only | true | 3 | 3 | 3 | 1/1 | correct |
| secrets | any form | 1 | 1 | 1 | 9/9 | ignored by design |
| security_opt | any form | 13 | 8 | 8 | 6/6 | ignored by design |
| sysctls | any form | 1 | 1 | 1 | 2/2 | ignored by design |
| tmpfs | any form | 4 | 3 | 3 | 2/2 | ignored by design |
| user | interpolated | 2 | 2 | 2 | 1/26 | unresolved interpolation |
| user | numeric non-root user and group | 1 | 1 | 1 | 1/1 | correct |
| user | root user | 4 | 3 | 3 | 0/1 | wrong |
| volumes | short absolute bind | 15 | 8 | 4 | 8/8 | correct |
| volumes | short bind, relative | 183 | 52 | 33 | 0/2 | wrong |
| volumes | short bind, relative parent | 27 | 16 | 9 | 0/2 | wrong |
| volumes | short named volume | 129 | 38 | 24 | 2/2 | correct |
| volumes | short, interpolated source | 7 | 2 | 2 | 1/26 | unresolved interpolation |
| volumes (top-level) | plain definition | 116 | 43 | 24 | 1/1 | correct |

Occurrences by verdict (excluding `depends_on`, which is not in the key list):

| Verdict | Occurrences | Repository-weighted share |
|---|---|---|
| correct | 795/1169 (68.0%) | 68.7% |
| wrong | 214/1169 (18.3%) | 19.3% |
| unresolved interpolation | 109/1169 (9.3%) | 6.1% |
| ignored by design | 40/1169 (3.4%) | 3.9% |
| missing | 11/1169 (0.9%) | 2.0% |

Per key:

| Key | Occurrences | Verdicts |
|---|---|---|
| cap_add | 14 | correct 14 |
| cap_drop | 16 | correct 16 |
| devices | 11 | correct 11 |
| expose | 1 | correct 1 |
| extra_hosts | 1 | ignored by design 1 |
| image | 230 | correct 175; unresolved interpolation 55 |
| ipc | 1 | ignored by design 1 |
| network_mode | 9 | missing 9 |
| networks | 90 | correct 76; ignored by design 14 |
| networks (top-level) | 37 | correct 32; ignored by design 5 |
| ports | 251 | correct 206; unresolved interpolation 45 |
| privileged | 2 | missing 2 |
| read_only | 3 | correct 3 |
| secrets | 1 | ignored by design 1 |
| security_opt | 13 | ignored by design 13 |
| sysctls | 1 | ignored by design 1 |
| tmpfs | 4 | ignored by design 4 |
| user | 7 | wrong 4; unresolved interpolation 2; correct 1 |
| volumes | 361 | wrong 210; correct 144; unresolved interpolation 7 |
| volumes (top-level) | 116 | correct 116 |

## All fetched files

Files 86 (YAML not parsed: 3), repositories 40, services 437.

| Key | Variant | Occurrences | Files | Repositories | Fixtures (exact) | Verdict |
|---|---|---|---|---|---|---|
| cap_add | net-admin | 4 | 3 | 3 | 1/1 | correct |
| cap_add | net-bind-service | 1 | 1 | 1 | 1/1 | correct |
| cap_add | net-raw | 4 | 3 | 3 | 1/1 | correct |
| cap_add | sys-nice | 1 | 1 | 1 | 1/1 | correct |
| cap_add | sys-ptrace | 2 | 2 | 1 | 1/1 | correct |
| cap_add | sys-rawio | 1 | 1 | 1 | 1/1 | correct |
| cap_add | sys-resource | 1 | 1 | 1 | 1/1 | correct |
| cap_drop | ALL | 16 | 7 | 7 | 3/3 | correct |
| devices | path | 11 | 1 | 1 | 1/1 | correct |
| expose | single port | 1 | 1 | 1 | 2/2 | correct |
| extra_hosts | any form | 1 | 1 | 1 | 6/6 | ignored by design |
| image | bare name | 2 | 1 | 1 | 1/1 | correct |
| image | digest | 9 | 2 | 2 | 1/1 | correct |
| image | interpolated | 55 | 16 | 7 | 1/26 | unresolved interpolation |
| image | namespace | 2 | 1 | 1 | 1/1 | correct |
| image | registry host | 18 | 16 | 12 | 1/1 | correct |
| image | registry with port | 6 | 2 | 1 | 1/1 | correct |
| image | tag | 154 | 48 | 27 | 1/1 | correct |
| ipc | any form | 1 | 1 | 1 | 2/2 | ignored by design |
| network_mode | bridge or other | 1 | 1 | 1 | 0/1 | missing |
| network_mode | host | 13 | 7 | 5 | 0/1 | missing |
| network_mode | service | 1 | 1 | 1 | 0/1 | missing |
| networks | list | 76 | 22 | 12 | 1/1 | correct |
| networks | map with endpoint attributes | 14 | 4 | 4 | 1/1 | ignored by design |
| networks (top-level) | driver bridge | 23 | 21 | 13 | 1/1 | correct |
| networks (top-level) | driver_opts | 1 | 1 | 1 | 1/1 | ignored by design |
| networks (top-level) | external | 6 | 6 | 3 | 2/2 | correct |
| networks (top-level) | internal | 3 | 3 | 3 | 1/1 | correct |
| networks (top-level) | ipam | 4 | 3 | 3 | 1/1 | ignored by design |
| ports | short, host address (IPv4) | 86 | 22 | 11 | 1/1 | correct |
| ports | short, interpolated | 45 | 8 | 8 | 1/26 | unresolved interpolation |
| ports | short, mapping | 120 | 36 | 24 | 2/2 | correct |
| ports | short, mapping to a low container port | 4 | 4 | 4 | 1/1 | correct |
| ports | short, privileged published port | 4 | 1 | 1 | 2/2 | correct |
| ports | short, udp | 3 | 3 | 2 | 1/1 | correct |
| privileged | true | 2 | 2 | 2 | 0/1 | missing |
| read_only | true | 3 | 3 | 3 | 1/1 | correct |
| secrets | any form | 1 | 1 | 1 | 9/9 | ignored by design |
| security_opt | any form | 13 | 8 | 8 | 6/6 | ignored by design |
| sysctls | any form | 1 | 1 | 1 | 2/2 | ignored by design |
| tmpfs | any form | 4 | 3 | 3 | 2/2 | ignored by design |
| user | interpolated | 2 | 2 | 2 | 1/26 | unresolved interpolation |
| user | numeric non-root user and group | 5 | 2 | 1 | 1/1 | correct |
| user | root user | 4 | 3 | 3 | 0/1 | wrong |
| volumes | short absolute bind | 29 | 9 | 4 | 8/8 | correct |
| volumes | short bind, relative | 188 | 55 | 33 | 0/2 | wrong |
| volumes | short bind, relative parent | 27 | 16 | 9 | 0/2 | wrong |
| volumes | short named volume | 137 | 43 | 24 | 2/2 | correct |
| volumes | short, interpolated source | 10 | 3 | 2 | 1/26 | unresolved interpolation |
| volumes (top-level) | external | 2 | 1 | 1 | 2/2 | correct |
| volumes (top-level) | plain definition | 122 | 47 | 24 | 1/1 | correct |

Occurrences by verdict (excluding `depends_on`, which is not in the key list):

| Verdict | Occurrences | Repository-weighted share |
|---|---|---|
| correct | 856/1244 (68.8%) | 68.8% |
| wrong | 219/1244 (17.6%) | 19.1% |
| unresolved interpolation | 112/1244 (9.0%) | 6.0% |
| ignored by design | 40/1244 (3.2%) | 3.9% |
| missing | 17/1244 (1.4%) | 2.1% |

Per key:

| Key | Occurrences | Verdicts |
|---|---|---|
| cap_add | 14 | correct 14 |
| cap_drop | 16 | correct 16 |
| devices | 11 | correct 11 |
| expose | 1 | correct 1 |
| extra_hosts | 1 | ignored by design 1 |
| image | 246 | correct 191; unresolved interpolation 55 |
| ipc | 1 | ignored by design 1 |
| network_mode | 15 | missing 15 |
| networks | 90 | correct 76; ignored by design 14 |
| networks (top-level) | 37 | correct 32; ignored by design 5 |
| ports | 262 | correct 217; unresolved interpolation 45 |
| privileged | 2 | missing 2 |
| read_only | 3 | correct 3 |
| secrets | 1 | ignored by design 1 |
| security_opt | 13 | ignored by design 13 |
| sysctls | 1 | ignored by design 1 |
| tmpfs | 4 | ignored by design 4 |
| user | 11 | correct 5; wrong 4; unresolved interpolation 2 |
| volumes | 391 | wrong 215; correct 166; unresolved interpolation 10 |
| volumes (top-level) | 124 | correct 124 |
