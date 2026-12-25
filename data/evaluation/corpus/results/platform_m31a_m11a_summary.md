# Platform Files: Analysis Outcome and Repeat Stability (M3.1a, M1.1a)

Aggregate figures for the platform files (confidential; no file, service, or image names). The evaluated image is `thesis-factsheet-example:c4936bd`; the scripts are those of the held-out run with the platform files in place of the public corpus. Every file counts as a headline file; rows that repeat the same files are marked.


Evaluated image `thesis-factsheet-example:c4936bd`; 83 Compose files from the platform; five runs per file with `PYTHONHASHSEED` 0--4.

## Outcome per File

| Outcome | Files |
|---|---|
| analysed | 79/83 (95.2%) |
| analysed with semantic-changing features present | 4/83 (4.8%) |

Pinned Compose reference (`config`, project directory = file folder, empty environment): valid for 83/83 (100.0%) of the files; the tool analysed 83/83 (100.0%).

Failure causes: none.

Reference rejections by cause: .

## Semantic-Changing and Other Features (files containing them)

| Feature | Files |
|---|---|
| interpolation | 4/83 (4.8%) |
| include | 0/83 (0.0%) |
| extends | 0/83 (0.0%) |
| env_file | 0/83 (0.0%) |
| profiles | 0/83 (0.0%) |
| build | 0/83 (0.0%) |
| anchors_or_merge | 0/83 (0.0%) |
| x_extension | 0/83 (0.0%) |
| yaml_error | 0/83 (0.0%) |

Services in the output: 200; files whose number of services in the output differs from the number of services declared in the first YAML document: 0.

## Repeat Stability (M1.1a on the corpus)

Files with five successful runs: 83; one distinct raw output: 83/83 (100.0%); one distinct risk content: 83/83 (100.0%).

Time per run: mean 0.65 s, maximum 1.20 s.

## Matched Scenario (outcome for an under-specified context, not a risk finding)

| Scenario | Services |
|---|---|
| Basic Scenario | 162 |
| Mixed Scenario | 37 |
| Hardened Scenario | 1 |

## Trait Prevalence (services with the trait, of the analysed services)

| Trait | Services |
|---|---|
| `external_network` | 195/200 (97.5%) |
| `named_volume` | 173/200 (86.5%) |
| `cap_add_CAP_NET_BIND_SERVICE` | 162/200 (81.0%) |
| `depends_on` | 85/200 (42.5%) |
| `cap_drop_all` | 38/200 (19.0%) |
| `unprivileged_port` | 32/200 (16.0%) |
| `internal_port` | 17/200 (8.5%) |
| `privileged_host_volume` | 13/200 (6.5%) |
| `read_only_filesystem` | 11/200 (5.5%) |
| `host_pid` | 7/200 (3.5%) |
| `privileged_flag` | 5/200 (2.5%) |
| `internal_network` | 5/200 (2.5%) |
| `cap_add_CAP_NET_ADMIN` | 5/200 (2.5%) |
| `non-root_user` | 5/200 (2.5%) |
| `cap_add_CAP_SYS_PTRACE` | 4/200 (2.0%) |
| `cap_add_CAP_SYS_ADMIN` | 4/200 (2.0%) |
| `host_network` | 4/200 (2.0%) |
| `privileged_port` | 2/200 (1.0%) |

## Enabled Attack Actions (services with the technique)

| Technique | Services |
|---|---|
| `ContainerExploitPublicFacingApp` | 195/200 (97.5%) |
| `ContainerDataFromLocalSystem` | 13/200 (6.5%) |
| `ContainerPtraceInjection` | 4/200 (2.0%) |
| `ContainerPtraceProcessDiscovery` | 4/200 (2.0%) |
| `ContainerSystemAdminEscape` | 4/200 (2.0%) |
| `ContainerPrivilegedPortNetworkDoS` | 2/200 (1.0%) |
| `ContainerPrivilegedPortServiceImpersonation` | 2/200 (1.0%) |
| `ContainerPrivilegedPortTrafficCapture` | 2/200 (1.0%) |
