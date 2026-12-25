# Pilot on the Development Set of the Public OT Corpus (P2)

Evaluated image `thesis-factsheet-example:c4936bd`; 162 Compose files from 20 development repositories at their pinned revisions (all files, not only the headline sample); five runs per file with `PYTHONHASHSEED` 0--4. Pilot results inform the design and are not headline evidence.

## Outcome per File

| Outcome | Files |
|---|---|
| analysed | 100/162 (61.7%) |
| analysed with semantic-changing features present | 62/162 (38.3%) |

Pinned Compose reference (`config`, project directory = file folder, empty environment): valid for 92/162 (56.8%) of the files; the tool analysed 162/162 (100.0%).

Failure causes: none.

Reference rejections by cause: service without image or build (38); missing required variable (16); other schema or syntax error (9); undefined service or network (7).

## Semantic-Changing and Other Features (files containing them)

| Feature | Files |
|---|---|
| interpolation | 60/162 (37.0%) |
| include | 2/162 (1.2%) |
| extends | 0/162 (0.0%) |
| env_file | 3/162 (1.9%) |
| profiles | 3/162 (1.9%) |
| build | 29/162 (17.9%) |
| anchors_or_merge | 17/162 (10.5%) |
| x_extension | 16/162 (9.9%) |
| yaml_error | 0/162 (0.0%) |

Services in the output: 841; files whose number of services in the output differs from the number of services declared in the first YAML document: 0.

## Repeat Stability (M1.1a on the corpus)

Files with five successful runs: 162; one distinct raw output: 162/162 (100.0%); one distinct risk content: 162/162 (100.0%).

Time per run: mean 0.61 s, maximum 2.11 s.

## Matched Scenario (outcome for an under-specified context, not a risk finding)

| Scenario | Services |
|---|---|
| Basic Scenario | 551 |
| Mixed Scenario | 290 |

## Trait Prevalence (services with the trait, of the analysed services)

| Trait | Services |
|---|---|
| `cap_add_CAP_NET_BIND_SERVICE` | 841/841 (100.0%) |
| `external_network` | 839/841 (99.8%) |
| `unprivileged_port` | 533/841 (63.4%) |
| `depends_on` | 498/841 (59.2%) |
| `named_volume` | 489/841 (58.1%) |
| `read_only_filesystem` | 375/841 (44.6%) |
| `privileged_host_volume` | 361/841 (42.9%) |
| `non-root_user` | 290/841 (34.5%) |
| `internal_port` | 26/841 (3.1%) |
| `privileged_port` | 15/841 (1.8%) |
| `host_pid` | 8/841 (1.0%) |
| `privileged_flag` | 6/841 (0.7%) |
| `cap_add_CAP_NET_ADMIN` | 2/841 (0.2%) |
| `host_network` | 2/841 (0.2%) |

## Enabled Attack Actions (services with the technique)

| Technique | Services |
|---|---|
| `ContainerExploitPublicFacingApp` | 839/841 (99.8%) |
| `ContainerDataFromLocalSystem` | 361/841 (42.9%) |
| `ContainerPrivilegedPortNetworkDoS` | 15/841 (1.8%) |
| `ContainerPrivilegedPortServiceImpersonation` | 15/841 (1.8%) |
| `ContainerPrivilegedPortTrafficCapture` | 15/841 (1.8%) |
| `ContainerFirewallDisable` | 1/841 (0.1%) |
| `ContainerNetworkBridgeEvasion` | 1/841 (0.1%) |

## Repositories

The largest repository contributes 88 of 162 files; counts above are per file and service and are therefore dominated by large repositories. Headline analyses cap each repository at ten files.

| Repository | Files | Analysed | Failed |
|---|---|---|---|
| 123Arp/railroad-north-distributed-plc-lab | 1 | 1 | 0 |
| MatrixEditor/ics-docker | 1 | 1 | 0 |
| MohitSingh-2335/DePIN-Guard | 1 | 1 | 0 |
| Mustry-Solutions/mustry-perspective-component-module | 1 | 1 | 0 |
| NexKernelSecurity/NexWarden | 1 | 1 | 0 |
| Virtual-Path/virtual-path-mes | 3 | 3 | 0 |
| apache/plc4x | 3 | 3 | 0 |
| apache/streampipes | 88 | 88 | 0 |
| eclipse-basyx/basyx-java-server-sdk | 20 | 20 | 0 |
| eclipse-ditto/ditto | 2 | 2 | 0 |
| edgexfoundry/edgex-compose | 21 | 21 | 0 |
| eris-ot/marlinspike | 1 | 1 | 0 |
| factorysemantics/factorysemantics-mes | 4 | 4 | 0 |
| foikwuogu/aipir | 1 | 1 | 0 |
| hendrikpriemer/ferrion-gateway | 2 | 2 | 0 |
| murat-suer/pdm-predictive-maintenance | 1 | 1 | 0 |
| mushorg/conpot | 1 | 1 | 0 |
| nilres/OpenECraft | 1 | 1 | 0 |
| riclolsen/json-scada | 3 | 3 | 0 |
| virtual-robotic/virtual-robotic | 6 | 6 | 0 |
