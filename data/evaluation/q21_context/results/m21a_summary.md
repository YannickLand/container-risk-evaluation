# M2.1a Results: Knowledge-Base Variation and Rule Properties

Computed with the independent calculator on the snapshot (no tool run): 22 scenarios, 15 techniques. A rating signature is the likelihood per technique together with the risk level per technique and consequence (impact without the scenario suffix, Amendment 3).

Distinct rating signatures across the scenarios: 17. Scenario groups that share one signature:

- BalancedContainerSecurityScenario, CISCompliantScenario, NISTCompliantScenario, ProductionScenario
- BasicScenario, HardenedScenario, MixedScenario

| Technique | Likelihood levels | Distinct likelihood levels | Risk levels | Distinct risk levels | Distinct signatures |
|---|---|---|---|---|---|
| ContainerCgroupDoS | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Minor, Moderate, Significant, Major | 4 | 5 |
| ContainerCgroupResourceHijacking | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Minor, Moderate, Significant | 3 | 5 |
| ContainerDataFromLocalSystem | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Minor, Moderate, Significant | 3 | 5 |
| ContainerExploitPublicFacingApp | Very Unlikely, Unlikely, Possible, Very Likely | 4 | Minor, Moderate, Major | 3 | 4 |
| ContainerFirewallDisable | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Minor, Moderate, Significant, Major | 4 | 5 |
| ContainerKernelModuleLoading | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Moderate, Significant, Major | 3 | 5 |
| ContainerLayer2MitM | Very Unlikely, Possible, Likely, Very Likely | 4 | Minor, Moderate, Significant, Major | 4 | 4 |
| ContainerNetworkBridgeEvasion | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Minor, Moderate, Significant, Major | 4 | 5 |
| ContainerOTNetworkAttack | Very Unlikely, Possible, Likely, Very Likely | 4 | Moderate, Significant, Major | 3 | 4 |
| ContainerPrivilegedPortNetworkDoS | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Minor, Moderate, Significant | 3 | 5 |
| ContainerPrivilegedPortServiceImpersonation | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Minor, Moderate, Significant, Major | 4 | 5 |
| ContainerPrivilegedPortTrafficCapture | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Minor, Moderate, Significant, Major | 4 | 5 |
| ContainerPtraceInjection | Very Unlikely, Unlikely, Possible, Likely, Very Likely | 5 | Moderate, Significant, Major | 3 | 5 |
| ContainerPtraceProcessDiscovery | Very Unlikely, Unlikely, Possible | 3 | Minor, Moderate | 2 | 3 |
| ContainerSystemAdminEscape | Very Unlikely, Unlikely, Possible, Very Likely | 4 | Moderate, Significant, Major | 3 | 4 |

## Property Checks on the Data

| Check | Result |
|---|---|
| all assumption weights non-negative | pass |
| state scores order Dissatisfied < Unknown < Satisfied | pass |
| likelihood matrix non-decreasing in exploitability and exposure | pass |
| risk matrix non-decreasing in likelihood and impact | pass |
