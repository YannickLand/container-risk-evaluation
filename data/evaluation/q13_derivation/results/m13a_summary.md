# M1.3a Results: Detector Applicability

Evaluated image `thesis-factsheet-example:c4936bd`. Expected states were fixed before the run (`probes.py`); each probe is a one-service Compose file (`inputs/`), run without overrides. The Hadolint failure probes use stand-in executables (`shims/`) that report the version and then time out, print text that is not JSON, print nothing, or exit with status 2.

## Inventory of the 45 Assumptions

| Class | Assumptions |
|---|---|
| detector from Compose | 4 |
| detector from Dockerfile (Hadolint) | 1 |
| verifier without detector | 1 |
| no verifier | 39 |

Assumptions with a verifier in the knowledge base:

| Assumption | Category | Verifier | Class | Coverage judgement (author-judged, labelled as such) |
|---|---|---|---|---|
| NET-1 | NetworkSecurity | absence of `external_network` (Compose) | detector from Compose | approximates: Segmentation is reduced to the absence of an external network; internal networks and `network_mode: none` count, other kinds of segmentation (several internal networks) are not distinguished. |
| IMG-1 | ContainerImageSecurity | presence of `dockerfile_no_findings` (Hadolint) | detector from Dockerfile (Hadolint) | approximates: A Hadolint run without findings stands for an image that was scanned and hardened; it says nothing about vulnerability scanning of the image. |
| RTS-1 | RuntimeSecurity | presence of `non-root_user` (Compose) | detector from Compose | partly: Only the Compose `user` field is read; a numeric non-root UID is Satisfied, named users and image defaults are not classified, and a Dockerfile `USER` is ignored. |
| RTS-2 | RuntimeSecurity | presence of `read_only_filesystem` (Compose) | detector from Compose | covers: `read_only: true` is the Compose expression of a read-only root filesystem; the assumption is not about writable `tmpfs` mounts. |
| RTS-3 | RuntimeSecurity | presence of `cap_drop_all`, absence of `cap_add_CAP_NET_ADMIN` and `cap_add_CAP_SYS_ADMIN` (Compose) | detector from Compose | partly: Only `cap_drop` ALL, `cap_add` NET_ADMIN and SYS_ADMIN are used; other capabilities and the privileged flag are not treated. |
| NET-2 | NetworkSecurity | presence of `host-level_firewall` (no emitting source) | verifier without detector | no detector: The Compose file cannot express a host-level firewall; the verifier trait has no emitting source. |

No-detector check: across the 555 trait-oracle fixtures that the tool analysed (3 failed or were rejected) and all probes, the 40 assumptions without a working detector were Unknown in every run.

## Probes (positive and negative)

| Probe | Assumption | Role | Setting | Dockerfile or Hadolint | Expected | Observed | Agree | Note |
|---|---|---|---|---|---|---|---|---|
| r1-uid-gid | RTS-1 | positive | `user: "1000:1000"` |  | Satisfied | Satisfied | yes |  |
| r1-uid | RTS-1 | positive | `user: "1000"` |  | Satisfied | Satisfied | yes |  |
| r1-name | RTS-1 | negative | `user: appuser` |  | Unknown | Satisfied | **no** | a named user cannot be classified without the image |
| r1-none | RTS-1 | negative | `(none)` |  | Unknown | Unknown | yes |  |
| r1-root-uid | RTS-1 | negative | `user: "0"` |  | Unknown | Unknown | yes | positive-evidence detector: root gives Unknown, not Dissatisfied |
| r1-root-name | RTS-1 | negative | `user: root` |  | Unknown | Unknown | yes |  |
| r1-root-pair | RTS-1 | negative | `user: "0:0"` |  | Unknown | Unknown | yes |  |
| r1-dockerfile-user | RTS-1 | negative | `(none)` | clean | Unknown | Unknown | yes | Dockerfile USER is not read (card prediction 2) |
| r2-true | RTS-2 | positive | `read_only: true` |  | Satisfied | Satisfied | yes |  |
| r2-false | RTS-2 | negative | `read_only: false` |  | Unknown | Unknown | yes |  |
| r2-none | RTS-2 | negative | `(none)` |  | Unknown | Unknown | yes |  |
| r2-tmpfs | RTS-2 | negative | `tmpfs:; - /tmp` |  | Unknown | Unknown | yes |  |
| r3-drop-all | RTS-3 | positive | `cap_drop:; - ALL` |  | Satisfied | Satisfied | yes |  |
| r3-drop-all-lower | RTS-3 | positive | `cap_drop: [all]` |  | Satisfied | Satisfied | yes |  |
| r3-none | RTS-3 | negative | `(none)` |  | Unknown | Unknown | yes |  |
| r3-drop-subset | RTS-3 | negative | `cap_drop: [NET_RAW]` |  | Unknown | Unknown | yes |  |
| r3-add-net-admin | RTS-3 | negative | `cap_add: [NET_ADMIN]` |  | Dissatisfied | Dissatisfied | yes |  |
| r3-add-sys-admin | RTS-3 | negative | `cap_add: [SYS_ADMIN]` |  | Dissatisfied | Dissatisfied | yes |  |
| r3-drop-all-add-net-admin | RTS-3 | negative | `cap_drop: [ALL]; cap_add: [NET_ADMIN]` |  | Dissatisfied | Dissatisfied | yes |  |
| r3-drop-all-add-ptrace | RTS-3 | positive | `cap_drop: [ALL]; cap_add: [SYS_PTRACE]` |  | Satisfied | Satisfied | yes | only NET_ADMIN and SYS_ADMIN are absence traits (partial coverage) |
| r3-privileged | RTS-3 | negative | `privileged: true` |  | Dissatisfied | Unknown | **no** | privileged grants all capabilities including NET_ADMIN and SYS_ADMIN |
| r3-add-all | RTS-3 | negative | `cap_add: [ALL]` |  | Dissatisfied | Unknown | **no** | ALL includes NET_ADMIN and SYS_ADMIN |
| n1-default | NET-1 | negative | `(none)` |  | Dissatisfied | Dissatisfied | yes | no network entry: default network, external |
| n1-internal | NET-1 | positive | `networks: [backend]; top-level: networks:;   backend:;     internal: true` |  | Satisfied | Satisfied | yes |  |
| n1-bridge | NET-1 | negative | `networks: [front]; top-level: networks:;   front:;     driver: bridge` |  | Dissatisfied | Dissatisfied | yes |  |
| n1-mixed | NET-1 | negative | `networks: [front, backend]; top-level: networks:;   front:;     driver: bridge;   backend:;     internal: true` |  | Dissatisfied | Dissatisfied | yes | one external network is enough |
| n1-none | NET-1 | positive | `network_mode: none` |  | Satisfied | Satisfied | yes |  |
| n1-host | NET-1 | negative | `network_mode: host` |  | Dissatisfied | Satisfied | **no** | the host network is external |
| n1-macvlan | NET-1 | negative | `networks: [lan]; top-level: networks:;   lan:;     driver: macvlan` |  | Dissatisfied | Dissatisfied | yes |  |
| i1-clean | IMG-1 | positive | `(none)` | clean | Satisfied | Satisfied | yes |  |
| i1-findings | IMG-1 | negative | `(none)` | findings | Unknown | Unknown | yes | presence-only verifier: findings give Unknown |
| i1-no-dockerfile | IMG-1 | negative | `(none)` |  | Unknown | Unknown | yes |  |
| i1-no-hadolint | IMG-1 | negative | `(none)` | clean no Hadolint | Unknown | Unknown | yes |  |
| i1-shim-timeout | IMG-1 | negative | `(none)` | clean timeout | Unknown | Satisfied | **no** | analysis did not complete: no verification |
| i1-shim-garbage | IMG-1 | negative | `(none)` | clean garbage | Unknown | Satisfied | **no** | unparsable output: no verification |
| i1-shim-empty | IMG-1 | negative | `(none)` | clean empty | Unknown | Satisfied | **no** | empty output: no verification |
| i1-shim-crash | IMG-1 | negative | `(none)` | clean crash | Unknown | Satisfied | **no** | exit status 2, empty output: no verification |
| n2-label | NET-2 | negative | `labels:;   firewall: host-level` |  | Unknown | Unknown | yes | no detector expected; no Compose input can establish a host firewall |
| n2-all-caps-net | NET-2 | negative | `cap_drop: [ALL]; network_mode: none` |  | Unknown | Unknown | yes | hardest Compose evidence for network protection; still no host firewall evidence |

Agreement per assumption:

| Assumption | Probes | Observed as expected |
|---|---|---|
| RTS-1 | 8 | 7 |
| RTS-2 | 4 | 4 |
| RTS-3 | 10 | 8 |
| NET-1 | 7 | 6 |
| IMG-1 | 8 | 4 |
| NET-2 | 2 | 2 |

## Hadolint Path in Four States (Amendment 3)

| Probe | State of the analysis | Dockerfile traits emitted | IMG-1 |
|---|---|---|---|
| i1-clean | completed, no findings | `dockerfile_analyzed`, `dockerfile_no_findings` | Satisfied |
| i1-findings | completed, with findings | `dockerfile_analyzed`, `dockerfile_apt_cleanup`, `dockerfile_recommended_packages`, `dockerfile_unpinned_packages` | Unknown |
| i1-no-dockerfile | not run (no Dockerfile) | none | Unknown |
| i1-no-hadolint | not run (Hadolint unavailable) | `dockerfile_analyzed` | Unknown |
| i1-shim-timeout | failed (timeout after 30 s) | `dockerfile_analyzed`, `dockerfile_no_findings` | Satisfied |
| i1-shim-garbage | failed (output is not JSON) | `dockerfile_analyzed`, `dockerfile_no_findings` | Satisfied |
| i1-shim-empty | failed (empty output) | `dockerfile_analyzed`, `dockerfile_no_findings` | Satisfied |
| i1-shim-crash | failed (exit status 2, empty output) | `dockerfile_analyzed`, `dockerfile_no_findings` | Satisfied |

Baseline (a service without settings, probe `r1-none`): every assumption is Unknown except NET-1, which is Dissatisfied because the default network counts as external (card prediction 4). Probes in which an assumption other than the probed one differs from this baseline: 2: r1-dockerfile-user (IMG-1); n2-all-caps-net (NET-1, RTS-3).
