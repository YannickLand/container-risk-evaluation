# Card Q3.1 predictions 4, 5, 9, 10: fixture evidence

## Prediction 4 host address of a published port

| Fixture | Expected (without image and default capabilities) | Reported |
|---|---|---|
| `ports-short-mapping` | `external_network` | `external_network`, `unprivileged_port` |
| `ports-short-host-ipv4` | `external_network`, `privileged_port` | `external_network`, `privileged_port` |
| `ports-short-host-ipv4-range` | `external_network` | `external_network` |
| `ports-short-host-ipv6-brackets` | `external_network`, `privileged_port` | `external_network` |
| `ports-short-host-ipv6-plain` | `external_network` | `external_network` |
| `ports-long-host-mode` | `external_network`, `privileged_port` | `external_network`, `privileged_port` |

## Prediction 5 keys expected to give no trait

| Fixture | Expected (without image and default capabilities) | Reported |
|---|---|---|
| `cgroup-parent` | `external_network` | `external_network` |
| `ipc-shareable` | `external_network` | `external_network` |
| `ipc-service` | `external_network` | `external_network` |
| `userns-host` | `external_network` | `external_network` |
| `security-bare` | `external_network` | `external_network` |
| `security-disabled` | `external_network` | `external_network` |
| `device-paths` | `device_access`, `external_network` | `external_network` |
| `device-cdi` | `device_access`, `external_network` | `external_network` |
| `sysctls-map` | `external_network` | `external_network` |
| `tmpfs-scalar` | `external_network` | `external_network` |
| `tmpfs-list` | `external_network` | `external_network` |
| `image-digest` | `external_network` | `external_network` |

## Prediction 9 definitions and keys not modelled

| Fixture | Expected (without image and default capabilities) | Reported |
|---|---|---|
| `top-volume-driver` | `external_network`, `named_volume` | `external_network`, `named_volume` |
| `volumes-from-service` | `external_network`, `privileged_host_volume` | `external_network` |
| `volumes-from-container` | `external_network` | `external_network` |
| `secrets-file-short` | `external_network` | `external_network` |
| `configs-file-short` | `external_network` | `external_network` |
| `uts-host` | `external_network` | `external_network` |
| `extra-hosts-equals` | `external_network` | `external_network` |
| `top-network-ipam` | `external_network` | `external_network` |
| `top-network-driver-opts` | `external_network` | `external_network` |
| `top-network-driver-host` | `external_network` | `external_network` |
| `top-network-driver-none` | - | `external_network` |

## Prediction 10 network attributes

| Fixture | Expected (without image and default capabilities) | Reported |
|---|---|---|
| `networks-internal-true` | `internal_network` | `internal_network` |
| `networks-internal-false` | `external_network` | `external_network` |
| `networks-external` | `external_network` | `external_network` |
| `networks-external-false` | `external_network` | `external_network` |
| `top-network-driver-macvlan` | `external_network`, `layer2_network` | `external_network`, `layer2_network` |
| `top-network-driver-ipvlan` | `external_network` | `external_network`, `layer2_network` |
| `network-mode-none` | - | - |
| `network-mode-host` | `external_network`, `host_network` | `host_network` |

## Probe for prediction 5: `cgroup_parent: host`

The oracle fixture uses an ordinary parent path and gives no trait. A service with `cgroup_parent: host` (alpine image, nothing else) is reported with: `external_network`, `host_cgroup`.
