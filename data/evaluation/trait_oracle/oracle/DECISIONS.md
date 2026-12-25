# Oracle Decisions

The oracle reflects configuration evidence, not observed execution. Case-family names ending in `*` cover all matching IDs in `expected_traits.json`.

The second-round rulings confirm D6 (R2), D7 and D8 (R3), D40 (R4), and D25, D26, D32 and D44 (R6). Superseded text is retained as history; D49 onward records the new decisions.

### D1: Capabilities present without `cap_add` (superseded by R1; see D49)
- Location: `container-spec.md`, `cap_add`; `trait_vocabulary.md`, capability traits
- Kind: runtime default not defined in documents
- Alternatives considered: Include the runtime's default effective privileges; include only additional capabilities explicitly configured.
- Choice: Report addition traits only for a nonempty, effective `cap_add` list because the vocabulary describes additions and the reference supplies no runtime default list.
- Cases affected: All active cases without a nonempty effective `cap_add`, notably `image-tag`, `cap-add-empty`, `privileged-true` and `cap-drop-*`.

### D2: Normalisation of individual capability names (partially superseded by R1; see D50)
- Location: `container-spec.md`, `cap_add`; `trait_vocabulary.md`, individual capability IDs
- Kind: reference ambiguity
- Alternatives considered: Match only the exact vocabulary spelling; treat the conventional `CAP_` prefix and case variants as alternative spellings of the same capability.
- Choice: Use the second interpretation for recognised capability names. The document specifies strings but does not state a case/prefix normalisation rule; passing `config` checks the fixture, not the runtime's interpretation.
- Cases affected: `cap-add-*-bare`, `cap-add-*-prefix`, `cap-add-*-lower`, `cap-add-*-lower-prefix`, `cap-add-*-mixed`.

### D3: Meaning of the `ALL` sentinel (superseded by R1; see D50, D51, D53 and D54)
- Location: `container-spec.md`, `cap_add`, `cap_drop`; `trait_vocabulary.md`, `cap_add_ALL` and `cap_drop: ALL`
- Kind: description ambiguity
- Alternatives considered: Enumerate every individual capability or include `privileged_flag` for `ALL`; recognise the special declaration without expanding the runtime capability set or conflating it with a different field. Match `ALL` exactly or normalise case.
- Choice: Report the generic operation and the dedicated `ALL` trait only, treating letter-case variants of `ALL` as the same sentinel. Privileged mode and adding all capabilities are different requests even where capabilities overlap.
- Cases affected: `cap-add-all-*`, `cap-drop-all-*`, `combined-isolation-controls`, `privileged-true`.

### D4: Empty capability lists
- Location: `container-spec.md`, `cap_add`, `cap_drop`; `trait_vocabulary.md`
- Kind: description ambiguity
- Alternatives considered: The presence of the key is enough; adding or dropping requires a nonempty request.
- Choice: An empty list requests no operation and has no capability trait.
- Cases affected: `cap-add-empty`, `cap-drop-empty`.

### D5: Drop and add requests together (superseded by R1; see D52, D53, D54 and D55)
- Location: `container-spec.md`, `cap_add`, `cap_drop`
- Kind: runtime default not defined in documents
- Alternatives considered: Compute a final capability set and report only net changes; report both operations.
- Choice: Report the explicit addition and removal requests independently. No claim is made about the final runtime set or ordering.
- Cases affected: `cap-drop-all-plus-add`.

### D6: Service with no network setting
- Location: `container-spec.md`, Implicit default network; `networks.md`, The default network and `internal`
- Kind: description ambiguity
- Alternatives considered: Report no trait because no network is declared explicitly; infer internal-only communication from the project-scoped default name; use the effective default network and its stated external connectivity.
- Choice: Report `external_network` on the ordinary implicit default network. A service on an explicitly internal `default` instead reports `internal_network`. External capability does not require a host-level port publication.
- Cases affected: All active cases using the default network, notably `image-tag`, `networks-empty-list`, `networks-empty-map`, `networks-default-internal`, `networks-unused-internal`.

### D7: Service with no `user`
- Location: `container-spec.md`, `user`
- Kind: runtime default not defined in documents
- Alternatives considered: Assume root unconditionally; assume a particular image user; defer to the image and infer no non-root trait without an explicit UID.
- Choice: The image sets the default user and root is the fallback if the image does not set one. The package does not provide image metadata, so no `non-root_user` is inferred without an explicit, determinate override.
- Cases affected: All active cases lacking `user`, notably `image-bare`, `image-tag`, `image-digest`.

### D8: Explicit named and numeric users
- Location: `container-spec.md`, `user`; `trait_vocabulary.md`, `non-root_user`
- Kind: description ambiguity
- Alternatives considered: Treat every username except `root` as non-root; require a Compose-visible nonzero UID; use the GID or numeric YAML spelling to decide.
- Choice: An explicit UID string above zero suffices with or without a group. `root` and UID zero do not qualify. An unverified username is insufficient evidence because the package cannot associate it with a UID. Compose rejects the unquoted integer rather than treating it as an equivalent UID string.
- Cases affected: `user-*`, `invalid-user-integer`, `combined-isolation-controls`.

### D9: Linux PID and cgroup namespace modes
- Location: `container-spec.md`, `pid`, `cgroup`
- Kind: reference ambiguity
- Alternatives considered: Make no PID inference because supported values are platform-specific; use the requested Linux host and peer mode interpretations. Conflate a host cgroup namespace with a parent cgroup.
- Choice: Use Linux configuration semantics: `pid: host` is a host request; a peer reference by itself does not establish host PID. `cgroup: host` means the runtime's namespace for the host-sharing trait; `private`, an unspecified mode or selection of a cgroup parent does not establish this trait.
- Cases affected: `pid-*`, `cgroup-*`, `combined-host-privileges`, `combined-isolation-controls`, indirect PID cases.

### D10: Unspecified cgroup and namespace runtime choices
- Location: `container-spec.md`, `cgroup`, `pid`, `uts`, `userns_mode`
- Kind: runtime default not defined in documents
- Alternatives considered: Choose a commonly used engine default; infer a host-sharing trait only from the effective setting.
- Choice: Do not infer default runtime namespace sharing. The oracle records explicit host modes where they match a trait; platform-dependent support is not tested.
- Cases affected: All active cases without an explicit PID or cgroup mode; `pid-container`, `cgroup-host`, `uts-host`, `userns-host`.

### D11: IPC isolation and sharing
- Location: `container-spec.md`, `ipc`
- Kind: vocabulary gap
- Alternatives considered: Overload a host namespace trait; report no IPC trait and retain a separate dependency if present.
- Choice: No trait describes private/shareable IPC or joining a peer's IPC namespace.
- Cases affected: `ipc-shareable`, `ipc-service`.

### D12: Host UTS namespace
- Location: `container-spec.md`, `uts`
- Kind: vocabulary gap
- Alternatives considered: Interpret any host namespace as a generic host-access trait; leave UTS unmodelled.
- Choice: The host PID, network and cgroup traits denote other namespaces; none denotes UTS.
- Cases affected: `uts-host`.

### D13: Parent cgroup selection
- Location: `container-spec.md`, `cgroup_parent`
- Kind: vocabulary gap
- Alternatives considered: Treat a parent path as host namespace sharing; record no trait for parent selection.
- Choice: Selecting a parent is not a cgroup namespace mode and has no corresponding trait.
- Cases affected: `cgroup-parent`.

### D14: User namespace selection
- Location: `container-spec.md`, `userns_mode`
- Kind: vocabulary gap
- Alternatives considered: Substitute root/non-root or host cgroup traits; keep separate concepts.
- Choice: There is no trait for host user namespace mode, and it does not establish either the process UID or cgroup namespace mode.
- Cases affected: `userns-host`.

### D15: Security options
- Location: `container-spec.md`, `security_opt`
- Kind: vocabulary gap
- Alternatives considered: Interpret a security option as changing the privilege flag or host firewall; leave label and privilege escalation options unmodelled.
- Choice: The vocabulary has neither a security-labelling trait nor a restriction-on-new-privileges trait, independently of option syntax and value.
- Cases affected: `security-*`.

### D16: Device requests versus actual device access
- Location: `container-spec.md`, `devices`; `trait_vocabulary.md`, `device_access`
- Kind: description ambiguity
- Alternatives considered: Require evidence that the named host device exists; report an effective mapping or CDI request as configuration-level device access.
- Choice: Use configuration-level access. A read-only device still qualifies, and an empty list does not qualify.
- Cases affected: `device-*`.

### D17: Device availability
- Location: `container-spec.md`, `devices`
- Kind: runtime default not defined in documents
- Alternatives considered: Assume device paths, permissions and CDI registries exist as requested; leave real availability unresolved.
- Choice: Do not validate device existence, CDI resolution or platform enforcement. The request suffices for the configuration trait.
- Cases affected: `device-paths`, `device-permissions`, `device-cdi`.

### D18: Identity of a privileged host directory (superseded by R5; see D61 and D62)
- Location: `container-spec.md`, `volumes`; `key_list.md`, Cases That Must Not Produce a Trait
- Kind: description ambiguity
- Alternatives considered: Classify every resolved absolute bind as privileged; use a syntactically absolute path pointing to an explicitly privileged host resource.
- Choice: `/etc` qualifies, ordinary application data does not, and resolving a relative fixture path does not make it a privileged source. No general sensitive-path catalogue is inferred. Read-only mounts can still expose sensitive data.
- Cases affected: `volume-bind-*`, `top-volume-bind`, `volumes-from-service*`, `combined-host-privileges`, indirect bind cases.

### D19: Per-mount security controls
- Location: `container-spec.md`, `volumes`, Short syntax and Long syntax
- Kind: vocabulary gap
- Alternatives considered: Treat a single read-only mount as a read-only container filesystem; give permissions, SELinux, propagation, source creation, consistency, copy policy and subpath no separate trait.
- Choice: These are mount-level settings and cannot establish `read_only_filesystem` by themselves. No trait distinguishes these options.
- Cases affected: `volume-bind-ro`, `volume-bind-selinux-*`, `volume-bind-long-options`, `volume-bind-long-relative`, `volume-named-ro`, `volume-named-long`, `volumes-from-service-ro`.

### D20: Platform-specific mount behaviour
- Location: `container-spec.md`, `volumes`; `volumes.md`, `driver`, `driver_opts`, `external`
- Kind: runtime default not defined in documents
- Alternatives considered: Require real mount creation, source directories, local SELinux support, external volumes, suitable drivers and an appropriate engine; check the requested model only.
- Choice: The oracle evaluates the static mount. The command does not demonstrate that the source directory or storage objects exist, remote storage is reachable, relabelling is supported, or a platform honours the requested mode.
- Cases affected: `volume-bind-*`, `volume-image-long`, `volume-npipe-long`, `volume-cluster-long`, `top-volume-*`, `volumes-from-*`, indirect bind cases.

### D21: Named volume backed by a host bind (partially superseded by R5; see D63)
- Location: `volumes.md`, `driver_opts`; `trait_vocabulary.md`, `named_volume` and `privileged_host_volume`
- Kind: description ambiguity
- Alternatives considered: Treat named volumes and binds as mutually exclusive; allow both when the named volume explicitly binds a privileged host directory.
- Choice: A named local-driver bind retains its name and exposes its declared backing host path, so both traits apply. An external declared name does not reveal its backing store.
- Cases affected: `top-volume-bind`, `top-volume-external`, `top-volume-external-name`.

### D22: Other volume types and backing metadata
- Location: `container-spec.md`, `volumes`, `tmpfs`; `volumes.md`, `driver_opts`, `external`
- Kind: vocabulary gap
- Alternatives considered: Classify temporary, image, named-pipe or anonymous mounts as named data volumes or privileged host directories; distinguish those descriptors only in fixture text.
- Choice: Only a persistent named mount qualifies for `named_volume`; a named cluster volume qualifies but its driver and cluster semantics do not have a trait. There are no traits for anonymous storage, the temporary file system and its options, image mounting, named pipes, NFS or an external volume's lifecycle.
- Cases affected: `volume-anonymous`, `volume-tmpfs-*`, `tmpfs-*`, `volume-image-long`, `volume-npipe-long`, `volume-cluster-long`, `top-volume-*`.

### D23: Access through `volumes_from`
- Location: `container-spec.md`, `volumes_from`; `trait_vocabulary.md`, volume and dependency traits
- Kind: description ambiguity
- Alternatives considered: Only report directly declared `volumes`; resolve donor mounts in the Compose model; guess external donor mounts.
- Choice: Inherit the known mounts of a local donor, retain the dependency and ignore the runtime-unknown contents of an external donor. Read-only inheritance does not remove access.
- Cases affected: `volumes-from-*`.

### D24: Implicit and external dependencies (amended by amendment 1)
- Location: `workload-spec.md`, `depends_on` and Restrictions; `container-spec.md`, `pid`, `ipc`, `network_mode`, `volumes_from`
- Kind: description ambiguity
- Alternatives considered: Recognise only a `depends_on` key; recognise explicit prerequisites outside that key, including an explicitly referenced runtime container.
- Choice: The trait description covers dependencies on services or containers, so named namespace and volume donor dependencies qualify. It does not include hypothetical services needed at runtime but not referenced.
- Cases affected: `depends-on-*`, `pid-service`, `pid-container`, `ipc-service`, `network-mode-service*`, `network-mode-container`, `volumes-from-*`.

### D25: Which side of a published port is privileged
- Location: `workload-spec.md`, `ports`, `expose`; `trait_vocabulary.md`, `privileged_port`
- Kind: description ambiguity
- Alternatives considered: Classify based on container target, host publication or either; treat the configuration as making no claim because the application listen socket is unknown.
- Choice: Treat the requested host binding as evidence. Target and `expose` values do not prove a process binds a socket. The threshold is strictly below 1024 and protocol/address do not change it.
- Cases affected: `ports-*`, `expose-low`, `expose-published*`, `include-merge-reset`, `include-merge-replace`.

### D26: Allocated port and host range semantics (amended by amendment 1)
- Location: `workload-spec.md`, `ports`, Short syntax and Long syntax
- Kind: reference ambiguity
- Alternatives considered: A low candidate anywhere in a range is enough; require a guaranteed privileged binding; interpret a short host range with one target as equivalent-number ranges only.
- Choice: Follow the short form documented example with one target and many host candidates, and distinguish it from fixed pairs. For allocation, report `privileged_port` only if all permissible host choices are below 1024. A fixed set of mappings qualifies if any fixed host port is low.
- Cases affected: `ports-short-target*`, `ports-short-privileged-range`, `ports-short-paired-cross-range`, `ports-short-candidate-*`, `ports-long-target-only`, `ports-long-range`, `ports-long-cross-range`.

### D27: Port publication options and firewall
- Location: `workload-spec.md`, `ports`
- Kind: vocabulary gap
- Alternatives considered: Treat loopback binding, protocol choice, the Swarm publication mode or a driver binding option as an active host firewall or host network namespace.
- Choice: These options configure publication, not an active firewall or a namespace. Port naming and application protocol hints have no trait.
- Cases affected: `ports-short-host-*`, `ports-short-tcp`, `ports-short-udp`, `ports-long-loopback`, `ports-long-ipv6`, `ports-long-udp`, `ports-long-host-mode`, `ports-long-ingress-mode`, `ports-long-hint`, `top-network-driver-opts`.

### D28: Internal port as a service property
- Location: `workload-spec.md`, `expose`, `ports`; `trait_vocabulary.md`, `internal_port`
- Kind: description ambiguity
- Alternatives considered: Any internally exposed port is sufficient, including in a service with other published ports; require that the service's explicit exposures are internal only.
- Choice: A nonempty `expose` with no published port qualifies. An empty list or concurrent publication does not. An internal port does not make a service's network internal.
- Cases affected: `expose-*`, `ports-*`, `combined-isolation-controls`.

### D29: Port runtime effects
- Location: `workload-spec.md`, `ports`, `expose`
- Kind: runtime default not defined in documents
- Alternatives considered: Guess image-applied exposure, runtime allocation, supported host addresses and Swarm behaviour; assess only declared exposure and publication.
- Choice: No image-supplied port, allocated port, runtime listening state or firewall installation is inferred. Validity of the configuration does not prove ports can be bound.
- Cases affected: `image-*`, `expose-*`, `ports-*`, `combined-isolation-controls`.

### D30: Network trait scope (superseded by R2; see D57, D58, D59 and D60)
- Location: `networks.md`, `internal`, `external`; `container-spec.md`, `network_mode`
- Kind: description ambiguity
- Alternatives considered: Treat external network as either outside the Compose project lifecycle, attached to the host's raw interfaces only, or any known outward-capable attachment. Treat an isolated attachment as sufficient for the internal trait even alongside a non-isolated attachment.
- Choice: An outward-capable attachment or host mode establishes external connectivity. Internal requires at least one known attachment and all attachments isolated. External lifecycle does not prove connectivity. No attachment implies neither trait.
- Cases affected: `network-mode-*`, `networks-*`, `top-network-driver-*`, indirect host-mode cases.

### D31: Host and none driver declarations (partially superseded by R2; see D57 and D59)
- Location: `networks.md`, `driver`; `container-spec.md`, `network_mode`
- Kind: reference ambiguity
- Alternatives considered: Interpret a driver string as identical to `network_mode`; classify the configuration only where the package actually states the namespace or reachability effect.
- Choice: The explicit `network_mode` is decisive. A named host/none driver attachment does not establish that a platform can create the network or attach in that mode; no connectivity trait is asserted in these driver-only probes. Ordinary managed bridge, overlay, macvlan and ipvlan declarations use the stated connectivity default.
- Cases affected: `top-network-driver-host`, `top-network-driver-none`, `top-network-driver-bridge`, `top-network-driver-overlay`, `top-network-driver-macvlan`, `top-network-driver-ipvlan`, `network-mode-host`, `network-mode-none`.

### D32: Layer-two network definition and driver details
- Location: `networks.md`, `driver`, `driver_opts`; `trait_vocabulary.md`, `layer2_network`
- Kind: description ambiguity
- Alternatives considered: Count any underlying Ethernet or virtual bridge; require an explicitly direct layer-two style attachment and distinguish the declared `l2` and `l3` ipvlan modes.
- Choice: Count macvlan and explicit `ipvlan_mode: l2` as direct layer-two requests; do not infer a default ipvlan mode or count an ordinary bridge. The package does not independently define the drivers' mode names, so this is a reviewable interpretation of the configured values, not a claim about available drivers.
- Cases affected: `top-network-driver-bridge`, `top-network-driver-overlay`, `top-network-driver-macvlan`, `top-network-driver-ipvlan`, `top-network-ipvlan-l2-literal`, `top-network-ipvlan-l3-literal`, `networks-mac`.

### D33: Namespace reuse with a known or opaque donor (partially superseded by R2; see D60)
- Location: `container-spec.md`, `network_mode`; `workload-spec.md`, Restrictions
- Kind: description ambiguity
- Alternatives considered: Only inspect a service's own `network_mode` token; use connectivity of a known donor; assume an external donor's network.
- Choice: A same-model donor supplies network namespace and connectivity information, while a separately named external container contributes only the explicitly visible dependency.
- Cases affected: `network-mode-service`, `network-mode-service-host`, `network-mode-service-internal`, `network-mode-container`.

### D34: Network lifecycle, driver, and address operations
- Location: `networks.md`, `external`, `driver`, `driver_opts`, `ipam`; `container-spec.md`, `networks`
- Kind: runtime default not defined in documents
- Alternatives considered: Assert that existing network objects and drivers are available, addresses and aliases are unoccupied, and actual routing has the requested properties; leave deployment properties unknown.
- Choice: Availability and actual routes are not observed. External lifecycle and arbitrary driver options do not settle isolation. Known configuration-level connectivity remains reportable.
- Cases affected: `networks-*`, `top-network-*`, `network-mode-container`, `network-mode-bridge`.

### D35: Additional network endpoint and driver settings
- Location: `container-spec.md`, `networks`; `networks.md`, `driver`, `driver_opts`, `ipam`, `external`
- Kind: vocabulary gap
- Alternatives considered: Interpret aliases or address choices as traffic redirection, priority as an explicit route through a proxy, or IPAM/driver options as a firewall; leave them unmodelled.
- Choice: Alias registration, static and link-local addresses, interface and MAC choices, gateway and attachment priority, external lifecycle, IPAM and generic driver options have no dedicated trait. No documented fixture routes through a proxy.
- Cases affected: `networks-aliases`, `networks-use-alias`, `networks-interface`, `networks-v4`, `networks-v6`, `networks-link-local`, `networks-mac`, `networks-endpoint-opts`, `networks-gateway-priority`, `networks-attach-priority`, `networks-external*`, `top-network-driver-*`, `top-network-ipam`, `top-network-driver-opts`.

### D36: Configuration and secret grants
- Location: `configs.md`, `secrets.md`; `container-spec.md`, `configs`, `secrets`
- Kind: vocabulary gap
- Alternatives considered: Treat access to a mounted config or secret as a named volume, host directory exposure, or a read-only filesystem; do not equate these settings.
- Choice: These grants and their permission/lifecycle settings have no trait, including file-backed implementations. A resource not granted to the service provides no access.
- Cases affected: `configs-*`, `secrets-*`, `interpolation-literal-dollar`.

### D37: Source support and metadata of secrets and configs
- Location: `container-spec.md`, `configs`, `secrets`; `configs.md`; `secrets.md`
- Kind: reference ambiguity
- Alternatives considered: The primary secret-source list rules out external secrets; the note also allows `external` and the config lookup convention extends to secrets. Treat optional mount metadata as uniformly realised.
- Choice: Include external secrets and renamed external secrets; only the config model is checked. For file-backed secrets, the service reference explicitly says that the specified IDs and mode are ignored by the runtime. For other sources the oracle does not infer effective file permissions or availability of external objects.
- Cases affected: `configs-external*`, `configs-*-long`, `secrets-external*`, `secrets-*-long`.

### D38: Sysctl assignment
- Location: `container-spec.md`, `sysctls`
- Kind: vocabulary gap
- Alternatives considered: Treat arbitrary namespaced kernel tuning as added capabilities or disabled firewall; report no sysctl trait.
- Choice: A parameter assignment does not by itself establish another trait, and successful validation does not test platform support for the assignment.
- Cases affected: `sysctls-map`, `sysctls-list`.

### D39: Static hostname mappings
- Location: `container-spec.md`, `extra_hosts`
- Kind: vocabulary gap
- Alternatives considered: Treat static resolution as traffic proxying or as a host firewall rule; treat it as unmodelled.
- Choice: No trait describes a static hostname-to-address mapping. It does not assert any proxy service or firewall policy.
- Cases affected: `extra-hosts-*`.

### D40: Image pinning and image-absent controls
- Location: `container-spec.md`, `image`; `trait_vocabulary.md`, image and Dockerfile traits
- Kind: vocabulary gap
- Alternatives considered: Treat tags, digests and registries as separate traits, or infer image vulnerabilities/defaults; report only the image selection. Omit `image` from a valid service as a negative control, or use service exclusion.
- Choice: No trait distinguishes pinning or image provenance. An active service with no `build` must select an image, directly or through composition. Inactive-profile cases control the image trait because there is no effective service; no Dockerfile trait is derived.
- Cases affected: All active cases, notably `image-*`; `profile-inactive-*`.

### D41: Traits for inactive profiles
- Location: `profiles.md`, Illustrative example; `howto-profiles.md`, Start specific profiles and Start multiple profiles
- Kind: description ambiguity
- Alternatives considered: Inspect the unselected source service as a dormant declaration; treat it as absent from the effective model. Mark exclusion as an invalid case.
- Choice: Missing effective service is intentional and results in a valid evasion case with an empty trait list, not a Compose error.
- Cases affected: `profile-inactive-*`, `profile-active-*`, `profile-wildcard-*`.

### D42: Short form of local `extends`
- Location: `workload-spec.md`, `extends`; `howto-extends.md`, Extending services within the same file
- Kind: reference ambiguity
- Alternatives considered: The specification's mapping requirement excludes the how-to's scalar form; treat the how-to's example as an additional local shorthand.
- Choice: Exercise both forms and expect the same inherited settings where supported by the reference command.
- Cases affected: `extends-local-string`, `extends-*`.

### D43: Extends path resolution and include scope
- Location: `howto-extends.md`, Relative paths; `include.md`, Short syntax, Long syntax, `path`, `project_directory`, `env_file`; `merge.md`
- Kind: reference ambiguity
- Alternatives considered: Read `extends` and `include` paths as interchangeable, or merge included resources into any same-named parent entries.
- Choice: Use explicit local fixture paths, keep included resources disjoint from the parent, and exercise Compose file merge only within an explicitly ordered include path list. This avoids extending the conflicting path examples to untested rules.
- Cases affected: `extends-file-*`, `include-*`.

### D44: Invalid probes versus permissive reference checks
- Location: `services.md`, lead section; `networks.md`, `external`; `key_list.md`, Invalid-Input Probes
- Kind: reference ambiguity
- Alternatives considered: Mark a network-only document or an external network with `internal: true` invalid solely from the written rules; omit them because this `config` accepts them; alter them to fail for an unrelated reason.
- Choice: The installed reference command accepted both trial inputs. Neither appears as an invalid fixture; an empty document, malformed YAML, invalid service shapes, undefined resources, and other consistently rejected cases probe invalidity instead. This observation does not establish what deployment would accept.
- Cases affected: `invalid-empty-file`, `invalid-service-string`, `invalid-services-sequence`, `invalid-network-undeclared`, `invalid-volume-external-driver`.

### D45: Platform-specific privilege and security enforcement
- Location: `container-spec.md`, `privileged`, `security_opt`, `sysctls`
- Kind: runtime default not defined in documents
- Alternatives considered: Interpret declaring a security property as proof it is enforced; record configuration and leave enforcement to the runtime.
- Choice: An explicit privilege flag qualifies without claiming any particular kernel permission. The reference does not establish the active labelling scheme, available modules, or whether a given namespaced sysctl or security option is enforceable.
- Cases affected: `privileged-true`, `privileged-false`, `combined-host-privileges`, indirect privileged cases, `security-*`, `sysctls-*`.

### D46: Meaning of an explicit read-only filesystem
- Location: `container-spec.md`, `read_only`, `volumes`; `trait_vocabulary.md`, `read_only_filesystem`
- Kind: description ambiguity
- Alternatives considered: Require every mounted path to be read-only; treat the setting as controlling the container filesystem independently of mounts.
- Choice: Report the explicit true setting and do not infer it from read-only resource mounts. This asserts neither writability of the filesystem by a particular user nor the absence of writable mounts.
- Cases affected: `read-only-*`, `volume-bind-ro`, `volume-named-ro`, `configs-*`, `secrets-*`, `combined-isolation-controls`.

### D47: Active firewall and proxy traits
- Location: `trait_vocabulary.md`, `host-level_firewall`, `proxy-redirect_network`; `workload-spec.md`, `ports`; `container-spec.md`, `extra_hosts`, `networks`
- Kind: description ambiguity
- Alternatives considered: Assume network isolation, loopback restrictions, names such as aliases, a static host mapping, or gateway selection denote an active firewall or a path via an explicit proxy; require a setting that declares the property.
- Choice: No fixture establishes actual firewall activation or proxy-based routing. Do not infer either from related settings or absence of general reachability.
- Cases affected: All cases, notably `ports-short-host-*`, `top-network-driver-opts`, `networks-internal-true`, `networks-aliases`, `extra-hosts-*`, `networks-gateway-priority`.

### D48: Deployment of remaining config and secret sources
- Location: `configs.md`, Examples; `secrets.md`, Examples; `container-spec.md`, `configs`, `secrets`
- Kind: runtime default not defined in documents
- Alternatives considered: Assume every resource exists and all controls are realised; distinguish modelled grants from resource lookup and mounting at deployment.
- Choice: The generated inputs supply only synthetic local data and environment values. No external object is looked up, no access is tested and unsupported runtime metadata is not inferred.
- Cases affected: `configs-*`, `secrets-*`.

### D49: Documented capability sets in the oracle
- Location: R1; `runtime_privilege.md`, Runtime privilege and Linux capabilities
- Kind: description ambiguity
- Alternatives considered: Reuse the old explicit-grant interpretation; project Docker's configured default or complete Linux capability set onto the vocabulary.
- Choice: Follow R1. The first capability table supplies the 14 defaults, and the union of both capability tables supplies the 41 named traits for the full set. No undefined trait is generated, and no capabilities are reported for invalid input or an inactive service.
- Cases affected: All cases, notably `image-tag`, `cap-add-empty`, `cap-drop-empty`, `cap-add-all-*`, `privileged-true`, `profile-inactive-*`.

### D50: Case and prefix handling for capability requests
- Location: R1; `runtime_privilege.md`, Runtime privilege and Linux capabilities; `container-spec.md`, `cap_add`, `cap_drop`
- Kind: reference ambiguity
- Alternatives considered: Use exact spelling; accept documented `CAP_` for named capabilities but enforce exact upper case; normalise named capabilities and accept `ALL` with any letter case. Treat `CAP_ALL` as another name for the sentinel.
- Choice: Normalise case for named capabilities and strip the documented optional prefix for either operation. Retain case-insensitive `ALL`, but do not extend the documented prefix equivalence of capability keys to the sentinel; `CAP_ALL` is not treated as a sentinel.
- Cases affected: `cap-add-*-bare`, `cap-add-*-prefix`, `cap-add-*-lower`, `cap-add-*-lower-prefix`, `cap-add-*-mixed`, `cap-add-all-*`, `cap-drop-all-*`, `cap-drop-default-subset`, `cap-drop-and-add-same`.

### D51: Generic capability traits record nonempty requests
- Location: R1; `trait_vocabulary.md`, `cap_add`, `cap_drop`, `cap_add_ALL`, `cap_drop: ALL`
- Kind: description ambiguity
- Alternatives considered: Report generic traits only when the effective set changes; equate the effective full set with explicit `cap_add: [ALL]`; report nonempty requests and their explicit sentinel regardless of their effect.
- Choice: `cap_add` and `cap_drop` require a respective nonempty list. The two sentinel traits require an explicit `ALL` in the respective list. Redundant requests and requests that have no effect in privileged mode still report generic or sentinel traits. Default or privileged capabilities do not imply an add declaration.
- Cases affected: `cap-add-empty`, `cap-drop-empty`, `cap-add-chown-*`, `cap-drop-subset`, `cap-add-all-*`, `cap-drop-all-*`, `cap-privileged-*`, `privileged-true`.

### D52: Named additions after drops
- Location: R1; `runtime_privilege.md`, Runtime privilege and Linux capabilities
- Kind: reference ambiguity
- Alternatives considered: Make named drops win an overlap; apply named drops to the default set first and then add the explicitly listed capabilities. Treat `cap_drop: [ALL]` as a ban that prevents later additions.
- Choice: For ordinary named additions, reduce the default set first, emptying it for `cap_drop: [ALL]`, then union the named additions. This follows the order in R1 and restores a name explicitly present in both lists.
- Cases affected: `cap-drop-default-subset`, `cap-drop-and-add-different`, `cap-drop-and-add-same`, `cap-drop-all-plus-add`, `cap-drop-all-plus-nondefault`.

### D53: Adding ALL with specific drops
- Location: R1; `runtime_privilege.md`, Runtime privilege and Linux capabilities (`--cap-add=ALL --cap-drop=MKNOD`)
- Kind: reference ambiguity
- Alternatives considered: Apply all explicit additions after all drops; preserve a specific drop when the addition uses `ALL`, even if the add list redundantly repeats the dropped name.
- Choice: In the `ALL` add branch, start with the full set and subtract named drops, as in the documented example. A named add alongside `ALL` does not start a second add phase.
- Cases affected: `cap-add-all-minus-drop`, `cap-add-all-with-overlap`, `cap-add-and-drop-all-minus-drop`.

### D54: ALL in both lists
- Location: R1; `runtime_privilege.md`, Runtime privilege and Linux capabilities
- Kind: reference ambiguity
- Alternatives considered: Reject the pair, return an empty set, or let the `ALL` add supersede clearing the default set and still honour specific drops.
- Choice: Treat the `ALL` drop as clearing the default set, then use the full set selected by `ALL` add, minus any specific drops. Both requests remain observable; `config` acceptance does not establish runtime precedence.
- Cases affected: `cap-add-and-drop-all`, `cap-add-and-drop-all-minus-drop`.

### D55: Privileged mode with capability lists
- Location: R1; `runtime_privilege.md`, Runtime privilege and Linux capabilities
- Kind: reference ambiguity
- Alternatives considered: Permit the lists to override privileged mode; report the unconditional complete set described for a privileged container.
- Choice: Privileged mode takes precedence for effective individual capabilities, including when a specific or `ALL` drop is also declared. Explicit generic and sentinel traits are unaffected.
- Cases affected: `cap-privileged-*`, `privileged-true`, `combined-host-privileges`, indirect privileged cases.

### D56: Host device access implied by privileged mode
- Location: `runtime_privilege.md`, Runtime privilege and Linux capabilities; `trait_vocabulary.md`, `device_access`
- Kind: description ambiguity
- Alternatives considered: Require a nonempty `devices` list even for privileged mode; treat the documented permission to access host devices as a configuration trait.
- Choice: Privileged mode grants access to host devices independently of `devices`, so it also reports `device_access`. An `ALL` capability addition alone does not grant devices. D16 still governs explicit mappings and CDI requests.
- Cases affected: `device-*`, `privileged-true`, `privileged-false`, `cap-privileged-*`, `cap-add-all-*`, `combined-host-privileges`, indirect privileged cases.

### D57: A driver that names the host is not network mode
- Location: R2; `networks.md`, `driver`; `container-spec.md`, `network_mode`
- Kind: description ambiguity
- Alternatives considered: Treat the `host` driver as proof that the service joins the host namespace; apply R2's defensive connectivity classification without inferring an additional namespace property.
- Choice: A top-level host-driver attachment is external unless explicitly and noncontradictorily isolated, like other connecting drivers. Only effective host network mode, including when inherited from a known donor, establishes `host_network`. R6 leaves the separate layer-two classification unchanged.
- Cases affected: `top-network-driver-*`, `top-network-ipvlan-*`, `network-mode-host`, `network-mode-service-host`, `network-mode-container-host`.

### D58: Which association contradicts internal-only connectivity
- Location: R2; `networks.md`, `external`, `internal`
- Kind: description ambiguity
- Alternatives considered: Prefer `internal: true` on an external network, treat it as invalid in the oracle despite observed acceptance, or count the external association in connectivity classification.
- Choice: `external: true` contradicts an isolation claim for the same network. An external lifecycle association or another attachment with no verified isolation makes the service external under R2, not internal-only. The accepted contradictory input is a valid classification probe, not a claim that the reference documents permit it at deployment (D44). `external: false` is not an isolation declaration.
- Cases affected: `networks-external*`, `networks-internal-true`, `networks-internal-false`, `networks-internal-mixed`.

### D59: Counting attachments with no connectivity
- Location: R2; `container-spec.md`, `network_mode`; `networks.md`, `driver`
- Kind: description ambiguity
- Alternatives considered: Count a declared `none` network as an internal attachment, as an external attachment by default, or as no attachment.
- Choice: `network_mode: none` and the documented example of a non-connecting driver, `none`, contribute zero attachments even if a definition also says `internal: true`. If a separate real isolated attachment exists, the service is internal-only; otherwise having no real attachments gives neither trait.
- Cases affected: `network-mode-none`, `network-mode-service-none`, `network-mode-container-none`, `top-network-driver-none*`.

### D60: Donor selection and inherited connectivity
- Location: R2; `container-spec.md`, `network_mode`; `services.md`, `container_name`; `workload-spec.md`, Restrictions
- Kind: reference ambiguity
- Alternatives considered: Match a `container:` reference to an arbitrary same-spelled service key, infer a runtime-generated container ID, or require a declared `container_name`; stop at the first donor or follow a chain in the model.
- Choice: Look up `service:` by service key and `container:` by an exact declared container name. Do not guess a runtime-generated identifier. Follow known donor chains to the effective mode or attachments, including no connectivity. Treat an unresolved donor as external when the input is valid, and retain the separate dependency trait. A missing required `service:` reference rejected by `config` still yields no traits.
- Cases affected: `network-mode-service*`, `network-mode-container*`, `invalid-profiles-reference`.

### D61: Home-relative bind sources
- Location: R5; `container-spec.md`, `volumes`
- Kind: reference ambiguity
- Alternatives considered: Treat `~` as an ordinary relative source; treat the leading character as a home-directory request and resolve it on the validation host.
- Choice: Count a declared leading `~` as a home-directory source under R5. The oracle classifies the declaration without knowing or inspecting the actual home directory and without assuming that the target exists.
- Cases affected: `volume-bind-home`, `volume-bind-long-home`.

### D62: Parent segments and host path normalisation
- Location: R5; `container-spec.md`, `volumes`; `include.md`, Short syntax, Long syntax
- Kind: description ambiguity
- Alternatives considered: Classify the canonical path and count `..` only when it provably escapes; count any declared parent segment; treat two dots embedded within a filename as a segment.
- Choice: Evaluate the composed source before host-path normalisation. A leading `/` or a full slash-delimited `..` segment qualifies even if normalisation returns inside the project. Dots inside a name do not qualify. Only the host source matters: neither the container target nor an absolute path produced from a safe relative source changes the result. This test uses the slash-based syntax in R5 and includes file and socket sources as well as directories.
- Cases affected: `volume-bind-*`, `volumes-from-service-parent`, `include-*-relative-bind`, `include-relative-parent-bind`, indirect bind cases.

### D63: Apply the source rule to named host binds, not to opaque volumes
- Location: R5; `volumes.md`, `driver_opts`; `container-spec.md`, `volumes_from`
- Kind: description ambiguity
- Alternatives considered: Treat an `o` option with additional flags differently from a bare `bind`, treat any absolute device entry or a platform lookup as a bind, or require the declared local-driver bind pattern.
- Choice: Recognise `bind` as a token within the local driver's comma-separated option list. Apply R5 to the declared backing host path and retain `named_volume` independently. Do not infer local binding from NFS or an external name. When a declared service supplies an inherited bind, classify the donor's source before path resolution; an opaque container donor has no inferable mount sources.
- Cases affected: `top-volume-bind*`, `top-volume-nfs`, `top-volume-external*`, `volumes-from-*`.

### D64: Configured capabilities versus runtime availability
- Location: R1 and R3; `runtime_privilege.md`, Runtime privilege and Linux capabilities; `container-spec.md`, `privileged`, `user`
- Kind: runtime default not defined in documents
- Alternatives considered: Filter the documented set according to the local kernel, image identity or non-root process runtime; count the configuration-level set defined by R1.
- Choice: Use the documented set even when a capability depends on a kernel version, module or security implementation, and do not infer a per-process capability set from the UID. R3's numeric UID rule remains independent. The validator does not observe kernel grants.
- Cases affected: All active cases, notably `cap-add-checkpoint-restore-*`, `user-*`, `cap-privileged-*`, `combined-isolation-controls`.

### D65: Explicit startup dependencies only (2026-12-13, amendment 1, ruling A)
- Location: `amendments.md`, Amendment 1, Ruling A; `workload-spec.md`, `depends_on` and Restrictions
- Kind: description ambiguity
- Alternatives considered: Treat donor references or dependency metadata inferred by Compose as explicit startup dependencies; require an explicit `depends_on` key that remains part of the effective service.
- Choice: Only an explicit effective `depends_on` key establishes the trait, independently of privileges. The existing empty-list fixture has no such key in the reference output. PID, IPC, network and mount donor references alone do not qualify. D60's donor lookup and connectivity decisions remain unchanged; its reference to the dependency trait is subject to this amendment of D24.
- Cases affected: `depends-on-*`, `pid-service`, `pid-container`, `ipc-service`, `network-mode-service*`, `network-mode-container*`, `volumes-from-*`.

### D66: Any permissible published host port below 1024 (2026-12-13, amendment 1, ruling B)
- Location: `amendments.md`, Amendment 1, Ruling B; `workload-spec.md`, `ports`, Short syntax and Long syntax
- Kind: description ambiguity
- Alternatives considered: Require every candidate to be privileged; report the trait if any permissible host port is privileged.
- Choice: An explicitly specified set of host ports qualifies if at least one permissible port is strictly below 1024. The rule covers paired ranges, single-target candidate ranges or lists and long syntax ranges. An unspecified host port does not assert such a candidate. Fixed single mappings and the host-side interpretation in D25 are unchanged.
- Cases affected: `ports-short-candidate-cross-range`, `ports-long-cross-range`; controls include `ports-short-candidate-range`, `ports-short-candidate-high-range`, `ports-short-paired-cross-range`, `ports-long-range`, `ports-short-threshold-1024`.
