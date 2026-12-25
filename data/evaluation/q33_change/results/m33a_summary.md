# M3.3a Results: Trait-Gate Sweep

Evaluated image `thesis-factsheet-example:c4936bd`. For each of the 15 attack techniques, the full factorial of presence and absence of the Compose settings that produce its required traits (taken from the ontology data) in a one-service fixture: 44 fixtures, of which 44 are valid for the Compose reference (Docker Compose 5.7.0). Expected: the action applies if and only if all required traits are present (intended presence by construction of the setting, not the tool's output).

Action set equals the expected one in 44/44 (100.0%) of the combinations.

| Technique | Required traits | Combinations | Equal |
|---|---|---|---|
| ContainerCgroupDoS | host_cgroup | 2 | 2/2 |
| ContainerCgroupResourceHijacking | host_cgroup | 2 | 2/2 |
| ContainerDataFromLocalSystem | privileged_host_volume | 2 | 2/2 |
| ContainerExploitPublicFacingApp | external_network | 2 | 2/2 |
| ContainerFirewallDisable | cap_add_CAP_NET_ADMIN, host_network | 4 | 4/4 |
| ContainerKernelModuleLoading | cap_add_CAP_SYS_MODULE | 2 | 2/2 |
| ContainerLayer2MitM | layer2_network | 2 | 2/2 |
| ContainerNetworkBridgeEvasion | cap_add_CAP_NET_ADMIN, host_network | 4 | 4/4 |
| ContainerOTNetworkAttack | layer2_network | 2 | 2/2 |
| ContainerPrivilegedPortNetworkDoS | cap_add_CAP_NET_BIND_SERVICE, privileged_port | 4 | 4/4 |
| ContainerPrivilegedPortServiceImpersonation | cap_add_CAP_NET_BIND_SERVICE, privileged_port | 4 | 4/4 |
| ContainerPrivilegedPortTrafficCapture | cap_add_CAP_NET_BIND_SERVICE, privileged_port | 4 | 4/4 |
| ContainerPtraceInjection | cap_add_CAP_SYS_PTRACE, host_pid | 4 | 4/4 |
| ContainerPtraceProcessDiscovery | cap_add_CAP_SYS_PTRACE, host_pid | 4 | 4/4 |
| ContainerSystemAdminEscape | cap_add_CAP_SYS_ADMIN | 2 | 2/2 |

Deviations (with the extraction gap that causes them):

| Fixture | Expected applies | Reported | Required traits missed by the tool | Absent traits reported by the tool |
|---|---|---|---|---|
| none | | | | |
