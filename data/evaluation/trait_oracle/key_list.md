# Keys and Features to Cover

## Service-Level Keys

`privileged`, `cap_add`, `cap_drop`, `pid`, `ipc`, `uts`, `network_mode` (host, none, service, container), `cgroup`, `cgroup_parent`, `userns_mode`, `security_opt`, `devices`, `volumes` (absolute bind, relative bind, named, `tmpfs`, read-only, long syntax with bind options), `volumes_from`, `ports` (short, long, host address, privileged range, protocol), `expose`, `networks` (list and map, aliases, fixed addresses), `user`, `read_only`, `sysctls`, `secrets`, `configs`, `extra_hosts`, `image` (tag and digest pinning).

## Top-Level Keys

`networks` (`driver` including host, none, bridge, overlay, macvlan, ipvlan; `internal`; `external`; `driver_opts`; `ipam`), `volumes` (`driver`, `driver_opts` including bind-type options that map a named volume to a host path; `external`), `configs`, `secrets`.

Top-level networks and volumes are evaluated together with the service settings that use them.

## Fragment and Composition Features

`extends`, `include`, `profiles`, interpolation, and anchors or merge keys.

## Capabilities

The vocabulary contains traits for individual Linux capabilities. Cover each capability that has a trait in `trait_vocabulary.md` for `cap_add`, with capability names given with and without the `CAP_` prefix and in different letter case where the reference allows it. A single fixture that adds many capabilities may be used besides single-capability fixtures.

## Evasion Variants

For each of these critical settings, build variants that express the same effective setting through a different Compose mechanism. The expected traits are those of the effective configuration according to the reference.

- Critical settings: `pid: host`, `privileged: true`, `cap_add` with `SYS_PTRACE`, an absolute host bind mount, `network_mode: host`.
- Mechanisms: anchors, aliases, and merge keys; extension fields; interpolation with default values; interpolation with values from an environment file; `extends`; `include`; `profiles` (the service in a profile that is activated by the reference options of the case, and a service in a profile that is not activated).

## Invalid-Input Probes

Include a small number of invalid inputs, for each of which the reference command is expected to fail, so that the behaviour of an analysis on invalid input can be observed. Examples: a service value that is a string instead of a mapping; `cap_add` given as a string or a mapping instead of a list; `ports` given as a number; `volumes` given as a mapping; malformed YAML; an empty file; a file without `services`. Choose further examples from the reference's documented types.

## Cases That Must Not Produce a Trait

For every trait that the vocabulary defines for a Compose setting, include at least one case in which the setting is present but its value does not satisfy the trait description (for example an unprivileged port, `privileged: false`, `pid` naming another container, a relative host path where the trait requires an absolute path, a named volume where a host path is required).
