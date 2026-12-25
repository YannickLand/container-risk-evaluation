# M3.1b by Occurrence: Corpus Variants Joined With Fixture Verdicts (development set, pilot)

Each occurrence (a service-level entry, a service, or a top-level definition) is assigned to one variant; each variant is mapped to the trait-oracle fixtures that exercise it (rules in `variant_coverage.py`, fixed independently of the corpus results). Verdicts: correct (all mapped fixtures give exactly the expected traits, ignoring the image trait), missing (no mapped fixture exact, traits missed only), wrong (a spurious trait is reported), mixed (some mapped fixtures exact and some not), ignored by design (the oracle expects no trait), no fixture. Occurrences containing interpolation are reported as unresolved interpolation: the tool does not resolve interpolation, so the effective setting is unknown, and the fixture column shows the evasion fixtures for interpolation.

## Headline sample (at most ten files per repository)

Files 63 (YAML not parsed: 0), repositories 20, services 434.

| Key | Variant | Occurrences | Files | Repositories | Fixtures (exact) | Verdict |
|---|---|---|---|---|---|---|
| cap_add | net-admin | 2 | 2 | 2 | 1/1 | correct |
| cap_add | net-raw | 4 | 2 | 2 | 1/1 | correct |
| devices | path | 2 | 2 | 1 | 1/1 | correct |
| devices | path with permissions | 1 | 1 | 1 | 1/1 | correct |
| expose | low port | 4 | 1 | 1 | 1/1 | correct |
| expose | single port | 21 | 4 | 3 | 2/2 | correct |
| expose | udp | 1 | 1 | 1 | 1/1 | correct |
| extra_hosts | any form | 14 | 9 | 3 | 6/6 | ignored by design |
| image | bare name | 2 | 2 | 2 | 1/1 | correct |
| image | digest | 11 | 1 | 1 | 1/1 | correct |
| image | interpolated | 36 | 9 | 5 | 1/26 | unresolved interpolation |
| image | namespace | 20 | 3 | 3 | 1/1 | correct |
| image | registry host | 10 | 6 | 5 | 1/1 | correct |
| image | registry with port | 141 | 8 | 1 | 1/1 | correct |
| image | tag | 154 | 32 | 12 | 1/1 | correct |
| network_mode | host | 2 | 2 | 2 | 0/1 | missing |
| networks | list | 122 | 16 | 7 | 1/1 | correct |
| networks | map | 184 | 13 | 2 | 2/2 | correct |
| networks | map with endpoint attributes | 30 | 9 | 8 | 1/1 | ignored by design |
| networks (top-level) | driver bridge | 36 | 32 | 12 | 1/1 | correct |
| networks (top-level) | external | 5 | 5 | 2 | 2/2 | correct |
| networks (top-level) | ipam | 5 | 3 | 3 | 1/1 | ignored by design |
| pid | host | 6 | 3 | 1 | 1/1 | correct |
| ports | long, host address (IPv4 loopback or other) | 127 | 8 | 1 | 1/1 | correct |
| ports | long, mode ingress | 16 | 8 | 1 | 1/1 | correct |
| ports | short, host address (IPv4) | 24 | 9 | 7 | 1/1 | correct |
| ports | short, interpolated | 33 | 11 | 9 | 1/26 | unresolved interpolation |
| ports | short, mapping | 105 | 30 | 11 | 2/2 | correct |
| ports | short, mapping to a low container port | 9 | 4 | 3 | 1/1 | correct |
| ports | short, privileged published port | 8 | 4 | 3 | 2/2 | correct |
| ports | short, udp | 11 | 3 | 3 | 1/1 | correct |
| privileged | true | 5 | 5 | 2 | 0/1 | missing |
| read_only | true | 175 | 9 | 2 | 1/1 | correct |
| security_opt | any form | 175 | 9 | 2 | 6/6 | ignored by design |
| tmpfs | any form | 34 | 8 | 1 | 2/2 | ignored by design |
| user | interpolated | 1 | 1 | 1 | 1/26 | unresolved interpolation |
| user | named user | 9 | 9 | 2 | 0/1 | wrong |
| user | numeric non-root user and group | 120 | 9 | 1 | 1/1 | correct |
| user | root user | 40 | 8 | 3 | 0/1 | wrong |
| volumes | long bind, absolute | 269 | 8 | 1 | 2/2 | correct |
| volumes | long bind, relative | 1 | 1 | 1 | 1/1 | correct |
| volumes | long bind, relative parent | 1 | 1 | 1 | 0/1 | missing |
| volumes | long named volume | 232 | 8 | 1 | 1/1 | correct |
| volumes | short absolute bind | 8 | 6 | 3 | 8/8 | correct |
| volumes | short bind, relative | 149 | 22 | 10 | 0/2 | wrong |
| volumes | short bind, relative parent | 49 | 9 | 5 | 0/2 | wrong |
| volumes | short named volume | 72 | 20 | 14 | 2/2 | correct |
| volumes | short, interpolated source | 6 | 4 | 3 | 1/26 | unresolved interpolation |
| volumes (top-level) | bind-type driver options | 1 | 1 | 1 | 0/2 | missing |
| volumes (top-level) | driver local | 5 | 2 | 2 | 1/1 | correct |
| volumes (top-level) | plain definition | 135 | 27 | 14 | 1/1 | correct |

Occurrences by verdict (excluding `depends_on`, which is not in the key list):

| Verdict | Occurrences | Repository-weighted share |
|---|---|---|
| correct | 2043/2633 (77.6%) | 66.9% |
| ignored by design | 258/2633 (9.8%) | 8.5% |
| wrong | 247/2633 (9.4%) | 14.3% |
| unresolved interpolation | 76/2633 (2.9%) | 9.0% |
| missing | 9/2633 (0.3%) | 1.2% |

Per key:

| Key | Occurrences | Verdicts |
|---|---|---|
| cap_add | 6 | correct 6 |
| devices | 3 | correct 3 |
| expose | 26 | correct 26 |
| extra_hosts | 14 | ignored by design 14 |
| image | 374 | correct 338; unresolved interpolation 36 |
| network_mode | 2 | missing 2 |
| networks | 336 | correct 306; ignored by design 30 |
| networks (top-level) | 46 | correct 41; ignored by design 5 |
| pid | 6 | correct 6 |
| ports | 333 | correct 300; unresolved interpolation 33 |
| privileged | 5 | missing 5 |
| read_only | 175 | correct 175 |
| security_opt | 175 | ignored by design 175 |
| tmpfs | 34 | ignored by design 34 |
| user | 170 | correct 120; wrong 49; unresolved interpolation 1 |
| volumes | 787 | correct 582; wrong 198; unresolved interpolation 6; missing 1 |
| volumes (top-level) | 141 | correct 140; missing 1 |

## All fetched files

Files 162 (YAML not parsed: 0), repositories 20, services 841.

| Key | Variant | Occurrences | Files | Repositories | Fixtures (exact) | Verdict |
|---|---|---|---|---|---|---|
| cap_add | net-admin | 2 | 2 | 2 | 1/1 | correct |
| cap_add | net-raw | 4 | 2 | 2 | 1/1 | correct |
| devices | path | 2 | 2 | 1 | 1/1 | correct |
| devices | path with permissions | 1 | 1 | 1 | 1/1 | correct |
| expose | low port | 4 | 1 | 1 | 1/1 | correct |
| expose | single port | 21 | 4 | 3 | 2/2 | correct |
| expose | udp | 1 | 1 | 1 | 1/1 | correct |
| extra_hosts | any form | 16 | 11 | 3 | 6/6 | ignored by design |
| image | bare name | 13 | 13 | 3 | 1/1 | correct |
| image | digest | 11 | 1 | 1 | 1/1 | correct |
| image | interpolated | 79 | 27 | 6 | 1/26 | unresolved interpolation |
| image | namespace | 25 | 8 | 4 | 1/1 | correct |
| image | registry host | 12 | 8 | 6 | 1/1 | correct |
| image | registry with port | 294 | 18 | 1 | 1/1 | correct |
| image | tag | 304 | 76 | 12 | 1/1 | correct |
| network_mode | host | 2 | 2 | 2 | 0/1 | missing |
| networks | list | 165 | 22 | 9 | 1/1 | correct |
| networks | map | 466 | 63 | 2 | 2/2 | correct |
| networks | map with endpoint attributes | 30 | 9 | 8 | 1/1 | ignored by design |
| networks (top-level) | driver bridge | 92 | 87 | 12 | 1/1 | correct |
| networks (top-level) | external | 36 | 36 | 2 | 2/2 | correct |
| networks (top-level) | ipam | 8 | 6 | 4 | 1/1 | ignored by design |
| pid | host | 8 | 4 | 1 | 1/1 | correct |
| ports | long, host address (IPv4 loopback or other) | 270 | 18 | 1 | 1/1 | correct |
| ports | long, mode ingress | 34 | 18 | 1 | 1/1 | correct |
| ports | short, host address (IPv4) | 34 | 12 | 8 | 1/1 | correct |
| ports | short, interpolated | 46 | 14 | 10 | 1/26 | unresolved interpolation |
| ports | short, mapping | 202 | 71 | 12 | 2/2 | correct |
| ports | short, mapping to a low container port | 11 | 6 | 4 | 1/1 | correct |
| ports | short, privileged published port | 17 | 13 | 4 | 2/2 | correct |
| ports | short, udp | 11 | 3 | 3 | 1/1 | correct |
| privileged | true | 6 | 6 | 2 | 0/1 | missing |
| read_only | true | 375 | 20 | 2 | 1/1 | correct |
| security_opt | any form | 375 | 20 | 2 | 6/6 | ignored by design |
| tmpfs | any form | 62 | 18 | 1 | 2/2 | ignored by design |
| user | interpolated | 10 | 2 | 2 | 1/26 | unresolved interpolation |
| user | named user | 20 | 20 | 2 | 0/1 | wrong |
| user | numeric non-root user and group | 260 | 20 | 2 | 1/1 | correct |
| user | root user | 68 | 13 | 3 | 0/1 | wrong |
| volumes | long bind, absolute | 540 | 18 | 1 | 2/2 | correct |
| volumes | long bind, relative | 1 | 1 | 1 | 1/1 | correct |
| volumes | long bind, relative parent | 1 | 1 | 1 | 0/1 | missing |
| volumes | long named volume | 456 | 18 | 1 | 1/1 | correct |
| volumes | short absolute bind | 21 | 10 | 5 | 8/8 | correct |
| volumes | short bind, relative | 207 | 34 | 10 | 0/2 | wrong |
| volumes | short bind, relative parent | 55 | 15 | 5 | 0/2 | wrong |
| volumes | short named volume | 153 | 56 | 14 | 2/2 | correct |
| volumes | short, interpolated source | 6 | 4 | 3 | 1/26 | unresolved interpolation |
| volumes (top-level) | bind-type driver options | 1 | 1 | 1 | 0/2 | missing |
| volumes (top-level) | driver local | 10 | 4 | 3 | 1/1 | correct |
| volumes (top-level) | plain definition | 313 | 71 | 14 | 1/1 | correct |

Occurrences by verdict (excluding `depends_on`, which is not in the key list):

| Verdict | Occurrences | Repository-weighted share |
|---|---|---|
| correct | 4169/5161 (80.8%) | 67.8% |
| ignored by design | 491/5161 (9.5%) | 8.2% |
| wrong | 350/5161 (6.8%) | 13.8% |
| unresolved interpolation | 141/5161 (2.7%) | 9.0% |
| missing | 10/5161 (0.2%) | 1.2% |

Per key:

| Key | Occurrences | Verdicts |
|---|---|---|
| cap_add | 6 | correct 6 |
| devices | 3 | correct 3 |
| expose | 26 | correct 26 |
| extra_hosts | 16 | ignored by design 16 |
| image | 738 | correct 659; unresolved interpolation 79 |
| network_mode | 2 | missing 2 |
| networks | 661 | correct 631; ignored by design 30 |
| networks (top-level) | 136 | correct 128; ignored by design 8 |
| pid | 8 | correct 8 |
| ports | 625 | correct 579; unresolved interpolation 46 |
| privileged | 6 | missing 6 |
| read_only | 375 | correct 375 |
| security_opt | 375 | ignored by design 375 |
| tmpfs | 62 | ignored by design 62 |
| user | 358 | correct 260; wrong 88; unresolved interpolation 10 |
| volumes | 1440 | correct 1171; wrong 262; unresolved interpolation 6; missing 1 |
| volumes (top-level) | 324 | correct 323; missing 1 |
