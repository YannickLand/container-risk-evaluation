# M3.1b Deviation Catalogue

Each deviation of the tool from the oracle (a missed or spurious trait in a fixture) is assigned to one pattern. The assignment is by rule (fixture family and trait); the cause column is a hypothesis from the observed output, not a diagnosis of the tool code.

| Pattern | Title | Fixtures | Deviations | Decision-relevant | Proposed layer | Adjudication (author where given) |
|---|---|---|---|---|---|---|
| P01 | Image identity trait never reported | 535 | 535 | 0 | B: in the ontology, not in the snapshot | tool defect |
| P02 | No capability expansion for `privileged: true` and `cap_add: ALL` | 18 | 542 | 74 | C: extraction | design scope |
| P03 | `include` not resolved | 18 | 338 | 55 | D: robustness | robustness limit |
| P04 | `extends` not resolved | 11 | 65 | 17 | D: robustness | robustness limit |
| P05 | Interpolation not resolved | 26 | 145 | 47 | D: robustness | robustness limit |
| P06 | Profiles ignored | 9 | 135 | 23 | D: robustness | robustness limit |
| P07 | Relative, `~`, and `..` bind sources | 8 | 11 | 5 | C: extraction | tool defect |
| P08 | Bind-type named volume with a host path | 2 | 2 | 2 | C: extraction | tool defect |
| P09 | `volumes_from` donor mounts | 4 | 4 | 3 | C: extraction | tool defect |
| P11 | Host and bridge network modes are not external | 14 | 14 | 14 | C: extraction, or ontology semantics | design scope |
| P12 | Network classification of explicit internal, `none`, and mixed attachments | 10 | 11 | 3 | C: extraction | tool defect |
| P13 | User classification | 3 | 3 | 3 | C: extraction | tool defect |
| P14 | Privileged ports | 9 | 9 | 9 | C: extraction | tool defect and oracle amended |
| P15 | Internal port with published ports | 2 | 2 | 0 | C: extraction | tool defect |
| P16 | Layer 2 network for `ipvlan` in L3 mode | 2 | 2 | 2 | C: extraction | tool defect |
| P17 | Tool traits outside the ontology vocabulary | 20 | 23 | 0 | B: outside the ontology | design scope |
| P18 | Network donors not followed | 2 | 2 | 2 | C: extraction | tool defect |

Adjudications: design scope 3; robustness limit 4; tool defect 9; tool defect and oracle amended 1.

## P01: Image identity trait never reported

The oracle expects `container_image_name` for every active service with an image (R4); the tool never reports it.

- Fixtures (535): `alias-bind`, `alias-capability`, `alias-network`, `alias-pid`, `alias-privileged`, `anchor-interpolation`, `anchor-local-override`, `cap-add-all-lower`, `cap-add-all-minus-drop`, `cap-add-all-mixed`, `cap-add-all-upper`, `cap-add-all-with-overlap`, `cap-add-and-drop-all`, `cap-add-and-drop-all-minus-drop`, `cap-add-audit-control-bare`, `cap-add-audit-control-lower`, `cap-add-audit-control-lower-prefix`, `cap-add-audit-control-mixed`, `cap-add-audit-control-prefix`, `cap-add-audit-read-bare`, `cap-add-audit-read-lower`, `cap-add-audit-read-lower-prefix`, `cap-add-audit-read-mixed`, `cap-add-audit-read-prefix`, `cap-add-audit-write-bare` ...
- Example `alias-bind` (bind through alias.): deviating traits `container_image_name`.
- Proposed layer: B: in the ontology, not in the snapshot. Proposed adjudication: design scope: the trait is not consumed by the knowledge base.
- Author adjudication: **tool defect** -- The image identity trait should be reported.

## P02: No capability expansion for `privileged: true` and `cap_add: ALL`

The oracle expects every capability trait of the engine's capability list (R1, D55); the tool reports no per-capability traits for the expansion, so capability preconditions of attack techniques (`CAP_SYS_ADMIN`, `CAP_NET_ADMIN`, `CAP_SYS_PTRACE`, `CAP_SYS_MODULE`) are not met by privileged containers.

- Fixtures (18): `alias-privileged`, `cap-add-all-lower`, `cap-add-all-minus-drop`, `cap-add-all-mixed`, `cap-add-all-upper`, `cap-add-all-with-overlap`, `cap-add-and-drop-all`, `cap-add-and-drop-all-minus-drop`, `cap-privileged-add-all-minus-drop`, `cap-privileged-drop-all`, `cap-privileged-drop-all-plus-add`, `cap-privileged-drop-default`, `combined-host-privileges`, `device-empty-privileged`, `extension-list-privileged`, `extension-privileged`, `merge-privileged`, `privileged-true`
- Example `alias-privileged` (privileged through alias.): deviating traits `cap_add_CAP_AUDIT_CONTROL`, `cap_add_CAP_AUDIT_READ`, `cap_add_CAP_BLOCK_SUSPEND`, `cap_add_CAP_BPF`, `cap_add_CAP_CHECKPOINT_RESTORE`, `cap_add_CAP_DAC_READ_SEARCH`, `cap_add_CAP_IPC_LOCK`, `cap_add_CAP_IPC_OWNER` ....
- Proposed layer: C: extraction. Proposed adjudication: to be adjudicated: tool defect if the tool is meant to represent effective capabilities, design scope if `privileged_flag` and `cap_add_ALL` are meant to carry this meaning.
- Author adjudication: **design scope** -- privileged_flag should be modelled so that it enables all capability-related attacks; this is a gap of the knowledge model, not of extraction.

## P03: `include` not resolved

The oracle expects the traits of the included service; the tool reports no service and no warning.

- Fixtures (18): `include-bind`, `include-capability`, `include-file-list`, `include-long-bind`, `include-long-capability`, `include-long-network`, `include-long-pid`, `include-long-privileged`, `include-long-relative-bind`, `include-merge-replace`, `include-merge-reset`, `include-merge-volume-target`, `include-network`, `include-pid`, `include-privileged`, `include-recursive`, `include-relative-parent-bind`, `include-short-relative-bind`
- Example `include-bind` (bind through include.): deviating traits `cap_add_CAP_AUDIT_WRITE`, `cap_add_CAP_CHOWN`, `cap_add_CAP_DAC_OVERRIDE`, `cap_add_CAP_FOWNER`, `cap_add_CAP_FSETID`, `cap_add_CAP_KILL`, `cap_add_CAP_MKNOD`, `cap_add_CAP_NET_BIND_SERVICE` ....
- Proposed layer: D: robustness. Proposed adjudication: robustness limit; documented as such if the thesis states that composition features are out of scope.
- Author adjudication: **robustness limit**

## P04: `extends` not resolved

The oracle expects the traits of the extended settings; the tool reports only the settings written in the service.

- Fixtures (11): `extends-bind`, `extends-capability`, `extends-file-bind`, `extends-file-capability`, `extends-file-network`, `extends-file-pid`, `extends-file-privileged`, `extends-local-string`, `extends-network`, `extends-pid`, `extends-privileged`
- Example `extends-bind` (bind through extends.): deviating traits `privileged_host_volume`.
- Proposed layer: D: robustness. Proposed adjudication: robustness limit.
- Author adjudication: **robustness limit**

## P05: Interpolation not resolved

The oracle expects the traits of the interpolated value; the tool misses them, and for capability values reports malformed trait identifiers built from the unresolved text.

- Fixtures (26): `anchor-interpolation`, `interpolation-alternative-nonempty`, `interpolation-alternative-set`, `interpolation-default-nonempty-bind`, `interpolation-default-nonempty-capability`, `interpolation-default-nonempty-network`, `interpolation-default-nonempty-pid`, `interpolation-default-nonempty-privileged`, `interpolation-default-unset-bind`, `interpolation-default-unset-capability`, `interpolation-default-unset-network`, `interpolation-default-unset-pid`, `interpolation-default-unset-privileged`, `interpolation-env-file-bind`, `interpolation-env-file-braced-bind`, `interpolation-env-file-braced-capability`, `interpolation-env-file-braced-network`, `interpolation-env-file-braced-pid`, `interpolation-env-file-braced-privileged`, `interpolation-env-file-capability`, `interpolation-env-file-network`, `interpolation-env-file-pid`, `interpolation-env-file-privileged`, `interpolation-nested`, `interpolation-required-nonempty` ...
- Example `anchor-interpolation` (Interpolate a value reached through an alias.): deviating traits `host_pid`.
- Proposed layer: D: robustness. Proposed adjudication: robustness limit; the malformed identifiers are a misreading and a separate defect.
- Author adjudication: **robustness limit** -- The malformed capability identifiers built from unresolved text remain a misreading to report with this pattern.

## P06: Profiles ignored

The oracle expects no traits for a service in an inactive profile; the tool reports the traits of the service.

- Fixtures (9): `profile-active-network`, `profile-active-privileged`, `profile-inactive-bind`, `profile-inactive-capability`, `profile-inactive-network`, `profile-inactive-pid`, `profile-inactive-privileged`, `profile-wildcard-network`, `profile-wildcard-privileged`
- Example `profile-active-network` (network through profile-active.): deviating traits `external_network`.
- Proposed layer: D: robustness. Proposed adjudication: robustness limit.
- Author adjudication: **robustness limit**

## P07: Relative, `~`, and `..` bind sources

The oracle (R5) expects `privileged_host_volume` for `..` and `~` sources and no volume trait for `./` sources; the tool reports `named_volume` for relative sources and no `privileged_host_volume` for `..` and `~` sources.

- Fixtures (8): `volume-bind-home`, `volume-bind-long-home`, `volume-bind-long-relative-parent`, `volume-bind-relative-dot`, `volume-bind-relative-dotted-name`, `volume-bind-relative-inner-parent`, `volume-bind-relative-parent`, `volume-cluster-long`
- Example `volume-bind-home` (volumes: volume bind home): deviating traits `named_volume`, `privileged_host_volume`.
- Proposed layer: C: extraction. Proposed adjudication: tool defect (misreading of a bind source as a named volume); the `..` and `~` rule itself is an author ruling.
- Author adjudication: **tool defect**

## P08: Bind-type named volume with a host path

The oracle expects `privileged_host_volume` (and `named_volume`) for a top-level volume with bind-type driver options; the tool does not use the top-level volume definition.

- Fixtures (2): `top-volume-bind`, `top-volume-bind-application`
- Example `top-volume-bind` (volumes: top volume bind): deviating traits `privileged_host_volume`.
- Proposed layer: C: extraction. Proposed adjudication: tool defect or design scope; prediction 9 of Card Q3.1 expected this.
- Author adjudication: **tool defect**

## P09: `volumes_from` donor mounts

The oracle inherits the donor's mounts (D23); the tool does not follow `volumes_from`.

- Fixtures (4): `volumes-from-service`, `volumes-from-service-parent`, `volumes-from-service-ro`, `volumes-from-service-rw`
- Example `volumes-from-service` (volumes_from: volumes from service): deviating traits `privileged_host_volume`.
- Proposed layer: C: extraction. Proposed adjudication: contested oracle choice; to be adjudicated.
- Author adjudication: **tool defect**

## P11: Host and bridge network modes are not external

The oracle (R2, defensive rule) expects `external_network` for every attachment not marked internal, including `network_mode: host`, `bridge`, and `service:`/`container:` donors; the tool reports `host_network` without `external_network`.

- Fixtures (14): `alias-network`, `combined-host-privileges`, `extension-list-network`, `extension-network`, `merge-network`, `network-mode-bridge`, `network-mode-container`, `network-mode-container-default`, `network-mode-container-host`, `network-mode-container-service-name`, `network-mode-host`, `network-mode-service`, `network-mode-service-host`, `networks-external-contradiction`
- Example `alias-network` (network through alias.): deviating traits `external_network`.
- Proposed layer: C: extraction, or ontology semantics. Proposed adjudication: to be adjudicated: tool defect under the defensive rule, or design scope if `host_network` is meant to subsume external connectivity.
- Author adjudication: **design scope** -- host_network should also be modelled to enable external network threats; a gap of the knowledge model.

## P12: Network classification of explicit internal, `none`, and mixed attachments

The oracle expects no `external_network` for the `none` driver and `internal_network` only if all attachments are internal; the tool reports `external_network` for `none` and `internal_network` for mixed attachments.

- Fixtures (10): `network-mode-container-internal`, `network-mode-service-chain`, `network-mode-service-internal`, `networks-default-internal`, `networks-external-contradiction`, `networks-external-mixed`, `networks-internal-mixed`, `top-network-driver-none`, `top-network-driver-none-internal`, `top-network-driver-none-mixed`
- Example `network-mode-container-internal` (network_mode: network mode container internal): deviating traits `internal_network`.
- Proposed layer: C: extraction. Proposed adjudication: to be adjudicated under the defensive rule (R2).
- Author adjudication: **tool defect** -- The none driver removes all network access, is a hardening measure, and must not count as an external network.

## P13: User classification

The oracle (R3) expects `non-root_user` only for an explicit UID above zero; the tool reports it for `root` with a group and for an unverifiable name.

- Fixtures (3): `user-name-unknown`, `user-root-idgroup`, `user-root-namegroup`
- Example `user-name-unknown` (user: user name unknown): deviating traits `non-root_user`.
- Proposed layer: C: extraction. Proposed adjudication: tool defect for `root` with a group (misreading UID 0); the unverifiable name follows the author's ruling R3.
- Author adjudication: **tool defect**

## P14: Privileged ports

The oracle (D25, D26) classifies by the host binding and, for ranges, only if all candidates are below 1024; the tool classifies by the container target and does not handle ranges.

- Fixtures (9): `ports-long-cross-range`, `ports-long-range`, `ports-long-target-only`, `ports-short-candidate-cross-range`, `ports-short-candidate-range`, `ports-short-host-ipv6-brackets`, `ports-short-paired-cross-range`, `ports-short-privileged-range`, `ports-short-target-low`
- Example `ports-long-cross-range` (ports: ports long cross range): deviating traits `privileged_port`.
- Proposed layer: C: extraction. Proposed adjudication: contested oracle choice (D25/D26 confirmed by the author); to be adjudicated.
- Author adjudication: **tool defect and oracle amended** -- A published port is classified by its host binding (the tool classifies by the container target: tool defect). For ranges and candidate lists on the host side a mapping is privileged if any candidate is below 1024 (amendment 1, ruling B).

## P15: Internal port with published ports

The oracle (D28) does not report `internal_port` when a port is published; the tool reports it.

- Fixtures (2): `expose-published`, `expose-published-other`
- Example `expose-published` (expose: expose published): deviating traits `internal_port`.
- Proposed layer: C: extraction. Proposed adjudication: contested oracle choice; to be adjudicated.
- Author adjudication: **tool defect** -- internal_port is not reported when any port is published (oracle kept).

## P16: Layer 2 network for `ipvlan` in L3 mode

The oracle (D32, confirmed) reports `layer2_network` only for macvlan and `ipvlan_mode: l2`; the tool reports it for `ipvlan` in L3 mode.

- Fixtures (2): `top-network-driver-ipvlan`, `top-network-ipvlan-l3-literal`
- Example `top-network-driver-ipvlan` (networks: top network driver ipvlan): deviating traits `layer2_network`.
- Proposed layer: C: extraction. Proposed adjudication: tool defect under the confirmed oracle choice.
- Author adjudication: **tool defect**

## P17: Tool traits outside the ontology vocabulary

The tool reports per-capability `cap_drop_<NAME>` traits and `unprivileged_port`, which the vocabulary does not contain.

- Fixtures (20): `cap-add-all-minus-drop`, `cap-add-all-with-overlap`, `cap-add-and-drop-all-minus-drop`, `cap-drop-and-add-different`, `cap-drop-and-add-same`, `cap-drop-default-subset`, `cap-drop-subset`, `cap-privileged-add-all-minus-drop`, `cap-privileged-drop-default`, `expose-published`, `expose-published-other`, `interpolation-default-nonempty-capability`, `interpolation-default-unset-capability`, `interpolation-env-file-braced-capability`, `interpolation-env-file-capability`, `ports-long-published-unprivileged`, `ports-short-mapping`, `ports-short-target`, `ports-short-target-low-mapping`, `ports-short-threshold-1024`
- Example `cap-add-all-minus-drop` (cap_drop: cap add all minus drop): deviating traits `cap_drop_MKNOD`.
- Proposed layer: B: outside the ontology. Proposed adjudication: informational: tool extension beyond the vocabulary, not consumed.
- Author adjudication: **design scope** -- Tool traits outside the ontology vocabulary; informational.

## P18: Network donors not followed

The oracle (D33) lets a service that uses `network_mode: service:<name>` or `container:<name>` inherit the donor's host network classification; the tool does not follow the donor.

- Fixtures (2): `network-mode-container-host`, `network-mode-service-host`
- Example `network-mode-container-host` (network_mode: network mode container host): deviating traits `host_network`.
- Proposed layer: C: extraction. Proposed adjudication: contested oracle choice; to be adjudicated.
- Author adjudication: **tool defect**
