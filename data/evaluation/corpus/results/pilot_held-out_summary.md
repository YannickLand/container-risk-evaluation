# Final Run on the Held-Out Set of the Public OT Corpus (P2)

Evaluated image `thesis-factsheet-example:c4936bd`; 86 Compose files from 40 held-out repositories at their pinned revisions (all files, not only the headline sample); five runs per file with `PYTHONHASHSEED` 0--4. Held-out run: scripts, rules, and expected results were frozen before the files were opened.

## Outcome per File

| Outcome | Files |
|---|---|
| analysed with semantic-changing features present | 55/86 (64.0%) |
| analysed | 28/86 (32.6%) |
| failed | 3/86 (3.5%) |

Pinned Compose reference (`config`, project directory = file folder, empty environment): valid for 61/86 (70.9%) of the files; the tool analysed 83/86 (96.5%).

Failure causes: YAML parse error (file not well-formed) (3).

Reference rejections by cause: missing required variable (9); other schema or syntax error (8); service without image or build (7); undefined service or network (1).

## Semantic-Changing and Other Features (files containing them)

| Feature | Files |
|---|---|
| interpolation | 45/86 (52.3%) |
| include | 1/86 (1.2%) |
| extends | 7/86 (8.1%) |
| env_file | 15/86 (17.4%) |
| profiles | 10/86 (11.6%) |
| build | 38/86 (44.2%) |
| anchors_or_merge | 15/86 (17.4%) |
| x_extension | 14/86 (16.3%) |
| yaml_error | 3/86 (3.5%) |

Services in the output: 437; files whose number of services in the output differs from the number of services declared in the first YAML document: 0.

## Repeat Stability (M1.1a on the corpus)

Files with five successful runs: 83; one distinct raw output: 83/83 (100.0%); one distinct risk content: 83/83 (100.0%).

Time per run: mean 0.72 s, maximum 1.95 s.

## Matched Scenario (outcome for an under-specified context, not a risk finding)

| Scenario | Services |
|---|---|
| Basic Scenario | 416 |
| Hardened Scenario | 11 |
| Mixed Scenario | 10 |

## Trait Prevalence (services with the trait, of the analysed services)

| Trait | Services |
|---|---|
| `cap_add_CAP_NET_BIND_SERVICE` | 422/437 (96.6%) |
| `external_network` | 415/437 (95.0%) |
| `named_volume` | 228/437 (52.2%) |
| `depends_on` | 180/437 (41.2%) |
| `unprivileged_port` | 159/437 (36.4%) |
| `cap_drop_all` | 16/437 (3.7%) |
| `privileged_host_volume` | 14/437 (3.2%) |
| `host_network` | 13/437 (3.0%) |
| `internal_network` | 8/437 (1.8%) |
| `non-root_user` | 7/437 (1.6%) |
| `privileged_port` | 6/437 (1.4%) |
| `cap_add_CAP_NET_ADMIN` | 4/437 (0.9%) |
| `read_only_filesystem` | 3/437 (0.7%) |
| `privileged_flag` | 2/437 (0.5%) |
| `cap_add_CAP_SYS_PTRACE` | 2/437 (0.5%) |
| `internal_port` | 1/437 (0.2%) |

## Enabled Attack Actions (services with the technique)

| Technique | Services |
|---|---|
| `ContainerExploitPublicFacingApp` | 415/437 (95.0%) |
| `ContainerDataFromLocalSystem` | 14/437 (3.2%) |
| `ContainerPrivilegedPortNetworkDoS` | 5/437 (1.1%) |
| `ContainerPrivilegedPortServiceImpersonation` | 5/437 (1.1%) |
| `ContainerPrivilegedPortTrafficCapture` | 5/437 (1.1%) |
| `ContainerFirewallDisable` | 1/437 (0.2%) |
| `ContainerNetworkBridgeEvasion` | 1/437 (0.2%) |

## Repositories

The largest repository contributes 16 of 86 files; counts above are per file and service and are therefore dominated by large repositories. Headline analyses cap each repository at ten files.

| Repository | Files | Analysed | Failed |
|---|---|---|---|
| Engineering-Research-and-Development/iotagent-opcua | 2 | 2 | 0 |
| GersonMoeller/opcua-mqtt-gateway | 1 | 1 | 0 |
| Gr33ndev/OpenAmpere | 1 | 1 | 0 |
| HanJaemin-kr/node-red-contrib-vibration | 1 | 1 | 0 |
| LGDiMaggio/predictive-maintenance-mcp | 1 | 1 | 0 |
| Man-Rust/Thinkforge-Digital-Twin | 1 | 1 | 0 |
| Navid-Moradimehr/Ravan | 2 | 1 | 1 |
| Ntandolis431/iiot-testbed | 1 | 1 | 0 |
| OpenPowerShift/Sysconex | 1 | 1 | 0 |
| Sparkz400/network-scope | 1 | 1 | 0 |
| Veldkornet/ha-hyxi-cloud | 2 | 2 | 0 |
| Zoel-Manchon/pyscan | 1 | 1 | 0 |
| Zylcyl/mes-max | 1 | 1 | 0 |
| amibhai/DARPAN | 1 | 1 | 0 |
| com-pas/compas-sitipe-service | 2 | 2 | 0 |
| ezhuk/bacnet-mcp | 1 | 1 | 0 |
| feitasIoT/CRose | 7 | 6 | 1 |
| guilhem0908/usine40-cell-pipeline | 1 | 1 | 0 |
| iot-solutions-ru/ispf | 16 | 16 | 0 |
| iplus-framework/iPlus | 1 | 1 | 0 |
| lgustavopalmieri/microbroker-mqtt-edge | 2 | 2 | 0 |
| lunasoft-llc/lunalink-examples | 1 | 1 | 0 |
| martidu4/honey-ai | 3 | 2 | 1 |
| mehmetemredereli9-glitch/FabrikaVerimlilik | 2 | 2 | 0 |
| mskvarc/andromeda | 8 | 8 | 0 |
| netbeheernederland/iec61850-websocket | 7 | 7 | 0 |
| nithya-prakash/FleetOps | 1 | 1 | 0 |
| otfabric/iec61850-interop | 1 | 1 | 0 |
| patdhlk/taktora | 1 | 1 | 0 |
| quentinnippert/bacnet-simulator | 2 | 2 | 0 |
| radikonreturn/manufacture-balance | 1 | 1 | 0 |
| reductstore/reductstore | 1 | 1 | 0 |
| referefref/Python-Honeypot-nx | 2 | 2 | 0 |
| sagoo-cloud/sagooiot | 1 | 1 | 0 |
| shrutej27/industrial-iot-data-pipeline | 2 | 2 | 0 |
| silverlabs-dev/Silver-OPCUA-Toolkit | 1 | 1 | 0 |
| smithaldon1/deltav-mcp | 1 | 1 | 0 |
| suoten/EdgeLiteGateway-Go | 2 | 2 | 0 |
| suoten/IoT-ZTNA | 1 | 1 | 0 |
| volkanalkilic/Proxus_MQTT_Bench | 1 | 1 | 0 |
