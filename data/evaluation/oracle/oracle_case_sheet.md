# Hand Oracle: Case Sheet

Purpose: an independent, hand-computed reading of the written specification, fixed before any program output is seen.
The sheet contains inputs only (states, weights, relations from the snapshot); it contains no results.

## Rules for Filling the Sheet

1. Compute only with the procedure of the specification (Chapter 5) and the weights and profiles in the tables; do not estimate new weights and do not run the tool or the calculator before the sheet is frozen.
2. Write your reading of a point where the text may admit more than one answer in the reading section below before computing the cases that depend on it.
3. If the text does not decide a point, write `gap`, name the two readings, and compute the case under both readings.
4. Fill the answer blocks; leave nothing implicit. Put reasoning only in the remarks fields.
5. Freeze the sheet in a commit before any comparison.

## Readings Fixed Before Computing

```
Reading A (rule whose weights are all zero; cases 5 and 10): ____
Reading B (final tie-break "first encountered in the snapshot"; case 8): ____
Other points where the text left a choice: ____
```

## Source of the Inputs

Snapshot data: 4b8e2dc93683d00c766557de0e2fce72e709ecc3d1f5a2884112dbadbe48aebf (risk export without computed ratings), 268ec16cc0f53a15ee0d73649b051f111298c67191666e802a22801321a26798 (rule export).


## Worksheet W1: Scenario Profiles

S = Satisfied, U = Unknown, D = Dissatisfied. Columns follow the order of the scenarios in the snapshot.

| Code | Scenario |
|---|---|
| S01 | BasicScenario |
| S02 | HardenedScenario |
| S03 | MixedScenario |
| S04 | AirGappedScenario |
| S05 | BalancedContainerSecurityScenario |
| S06 | BasicContainerSecurityScenario |
| S07 | CICDSecurityScenario |
| S08 | CISCompliantScenario |
| S09 | DevelopmentScenario |
| S10 | EdgeComputingScenario |
| S11 | HighRiskScenario |
| S12 | HybridCloudScenario |
| S13 | ImageSecurityFocusedScenario |
| S14 | MicroservicesScenario |
| S15 | NISTCompliantScenario |
| S16 | NetworkHardenedScenario |
| S17 | OWASPCheatSheetCompliantScenario |
| S18 | OWASPTop10CompliantScenario |
| S19 | OutdatedContainersScenario |
| S20 | ProductionScenario |
| S21 | RapidPrototypeScenario |
| S22 | RuntimeHardenedScenario |

| Assumption | S01 | S02 | S03 | S04 | S05 | S06 | S07 | S08 | S09 | S10 | S11 | S12 | S13 | S14 | S15 | S16 | S17 | S18 | S19 | S20 | S21 | S22 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AUTH-1 | U | U | U | S | S | S | U | S | D | S | D | S | U | S | S | S | U | S | U | S | D | U |
| AUTH-2 | U | U | U | S | S | D | U | S | D | S | D | S | U | S | S | S | U | U | U | S | D | U |
| AUTH-3 | U | U | U | S | S | D | U | S | D | S | D | U | U | S | S | S | S | U | U | S | D | U |
| CIC-1 | U | U | U | D | U | D | S | U | S | U | D | S | S | U | U | D | S | U | D | S | U | D |
| CIC-2 | U | U | U | D | U | D | S | U | S | U | D | U | S | U | U | D | S | U | D | S | U | D |
| CIC-3 | U | U | U | D | U | D | S | U | S | U | D | U | S | U | U | D | S | U | D | S | U | D |
| CIC-4 | U | U | U | D | U | D | S | S | S | U | D | U | S | U | S | D | S | S | D | S | U | D |
| CIC-5 | U | U | U | D | U | D | S | S | S | U | D | U | S | U | U | D | U | U | D | S | U | D |
| CIC-6 | U | U | U | D | U | D | S | U | S | U | D | U | S | U | S | D | U | S | D | S | U | D |
| CRM-1 | U | U | U | U | S | D | U | U | D | U | D | U | U | U | S | D | U | U | U | S | U | D |
| CRM-2 | U | U | U | U | S | D | U | U | D | U | D | U | U | U | S | D | U | U | U | S | U | D |
| CRM-3 | U | U | U | U | S | D | U | S | D | U | D | U | U | U | S | D | S | U | U | S | U | D |
| CRM-4 | U | U | U | U | S | D | U | S | D | U | D | U | U | U | S | D | U | U | U | S | U | D |
| HIS-1 | U | U | U | U | U | D | U | S | D | D | D | U | U | D | S | D | S | S | D | S | U | D |
| HIS-2 | U | U | U | U | U | D | U | U | D | D | D | U | U | D | S | D | S | S | D | S | U | D |
| HIS-3 | U | U | U | U | U | D | U | U | D | D | D | U | U | D | S | D | U | U | D | S | U | D |
| IMG-1 | D | S | D | D | S | S | S | S | D | U | D | S | S | U | S | U | S | U | D | S | D | S |
| IMG-2 | U | U | U | D | S | S | S | S | D | U | D | U | S | U | S | U | U | S | D | S | D | S |
| IMG-3 | U | U | U | D | S | D | S | S | D | U | D | U | S | U | S | U | S | S | D | S | D | S |
| IMG-4 | U | U | U | D | S | D | S | S | D | U | D | U | S | U | S | U | S | U | D | S | D | S |
| IMG-5 | U | U | U | D | S | D | S | S | D | U | D | U | S | U | S | U | U | S | D | S | D | S |
| IMG-6 | U | U | U | D | S | D | S | S | D | U | D | U | S | U | S | U | S | S | D | S | D | S |
| MON-1 | U | U | U | U | S | S | S | S | D | D | D | S | U | S | S | S | S | S | D | S | D | S |
| MON-2 | U | U | U | U | S | D | S | U | D | D | D | U | U | S | S | S | U | U | D | S | D | S |
| MON-3 | U | U | U | U | S | D | S | S | D | D | D | U | U | S | S | S | U | U | D | S | D | S |
| MON-4 | U | U | U | U | S | D | S | S | D | D | D | U | U | S | S | S | U | U | D | S | D | S |
| MON-5 | U | U | U | U | S | D | S | S | D | D | D | U | U | S | S | S | U | S | D | S | D | S |
| MON-6 | U | U | U | U | S | D | S | U | D | D | D | U | U | S | S | S | U | U | D | S | D | S |
| MON-7 | U | U | U | U | S | D | S | U | D | D | D | U | U | S | S | S | U | U | D | S | D | S |
| MON-8 | U | U | U | U | S | D | S | U | D | D | D | U | U | S | S | S | U | U | D | S | D | S |
| NET-1 | D | S | D | S | S | D | U | S | D | U | D | S | U | S | S | S | S | S | U | S | D | U |
| NET-2 | D | S | U | S | S | S | U | S | D | U | D | S | U | S | U | S | S | S | U | S | D | U |
| NET-3 | U | U | U | S | S | D | U | S | D | U | D | U | U | S | S | S | U | U | U | S | D | U |
| NET-4 | U | U | U | S | S | D | U | S | D | U | D | U | U | S | S | S | U | S | U | S | D | U |
| RTS-1 | U | S | S | U | S | S | U | S | D | S | D | S | U | D | S | U | S | S | D | S | D | S |
| RTS-2 | D | S | D | U | S | D | U | S | D | S | D | U | U | D | S | U | S | S | D | S | D | S |
| RTS-3 | U | S | S | U | S | S | U | S | D | S | D | U | U | D | S | U | S | S | D | S | D | S |
| RTS-4 | U | U | U | U | S | D | U | S | D | S | D | U | U | D | S | U | S | S | D | S | D | S |
| RTS-5 | U | U | U | U | S | D | U | S | D | S | D | U | U | D | S | U | S | S | D | S | D | S |
| RTS-6 | U | U | U | U | S | D | U | S | D | S | D | U | U | D | S | U | S | S | D | S | D | S |
| RTS-7 | U | U | U | U | S | D | U | S | D | S | D | U | U | D | S | U | S | S | D | S | D | S |
| SCM-1 | U | U | U | U | U | S | S | S | U | U | D | S | S | U | S | D | S | S | U | S | U | D |
| SCM-2 | U | U | U | U | U | S | S | S | U | U | D | U | S | U | S | D | S | S | U | S | U | D |
| SCM-3 | U | U | U | U | U | D | S | U | U | U | D | U | S | U | S | D | S | S | U | S | U | D |
| SCM-4 | U | U | U | U | U | D | S | S | U | U | D | U | S | U | S | D | U | U | U | S | U | D |

## Cases

### Case 1 (stage R3)

- Technique: `ContainerPrivilegedPortNetworkDoS` (ATT&CK `T1498`).
- Scenario: `AirGappedScenario`.
- Impacts of this action in this scenario (static data): `PortHijackingDoS_AirGappedScenario` with impact rating Moderate.
- Task: weighted exploitability and exposure scores, thresholds, ratings, likelihood, and the risk level for each impact.

| Assumption | Scenario state | Exploitability weight | Exposure weight | E: weight x score | X: weight x score |
|---|---|---|---|---|---|
| AUTH-1 | S | 0 | 0 | | |
| AUTH-2 | S | 3 | 3 | | |
| AUTH-3 | S | 3 | 3 | | |
| CIC-1 | D | 0 | 1 | | |
| CIC-2 | D | 0 | 1 | | |
| CIC-3 | D | 0 | 1 | | |
| CIC-4 | D | 0 | 1 | | |
| CIC-5 | D | 0 | 1 | | |
| CIC-6 | D | 0 | 1 | | |
| CRM-1 | U | 2 | 2 | | |
| CRM-2 | U | 2 | 2 | | |
| CRM-3 | U | 2 | 2 | | |
| CRM-4 | U | 2 | 2 | | |
| HIS-1 | U | 2 | 2 | | |
| HIS-2 | U | 0 | 0 | | |
| HIS-3 | U | 2 | 2 | | |
| IMG-1 | D | 0 | 1 | | |
| IMG-2 | D | 0 | 1 | | |
| IMG-3 | D | 0 | 1 | | |
| IMG-4 | D | 0 | 1 | | |
| IMG-5 | D | 0 | 1 | | |
| IMG-6 | D | 0 | 1 | | |
| MON-1 | U | 0 | 1 | | |
| MON-2 | U | 0 | 1 | | |
| MON-3 | U | 0 | 1 | | |
| MON-4 | U | 0 | 1 | | |
| MON-5 | U | 0 | 1 | | |
| MON-6 | U | 0 | 1 | | |
| MON-7 | U | 0 | 1 | | |
| MON-8 | U | 0 | 1 | | |
| NET-1 | S | 0 | 2 | | |
| NET-2 | S | 0 | 2 | | |
| NET-3 | S | 0 | 2 | | |
| NET-4 | S | 0 | 2 | | |
| RTS-1 | U | 0 | 0 | | |
| RTS-2 | U | 0 | 0 | | |
| RTS-3 | U | 0 | 0 | | |
| RTS-4 | U | 0 | 0 | | |
| RTS-5 | U | 0 | 0 | | |
| RTS-6 | U | 0 | 0 | | |
| RTS-7 | U | 0 | 0 | | |
| SCM-1 | U | 0 | 0 | | |
| SCM-2 | U | 0 | 0 | | |
| SCM-3 | U | 0 | 0 | | |
| SCM-4 | U | 0 | 0 | | |

```
Case 1
Exploitability: score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Exposure:       score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Likelihood: ____
Risk level per impact (impact id: level): ____
Reading choices / remarks: ____
```

### Case 2 (stage R3)

- Technique: `ContainerPrivilegedPortNetworkDoS` (ATT&CK `T1498`).
- Scenario: `NetworkHardenedScenario`.
- Impacts of this action in this scenario (static data): `PortHijackingDoS_NetworkHardenedScenario` with impact rating Moderate.
- Task: weighted exploitability and exposure scores, thresholds, ratings, likelihood, and the risk level for each impact.

| Assumption | Scenario state | Exploitability weight | Exposure weight | E: weight x score | X: weight x score |
|---|---|---|---|---|---|
| AUTH-1 | S | 0 | 0 | | |
| AUTH-2 | S | 3 | 3 | | |
| AUTH-3 | S | 3 | 3 | | |
| CIC-1 | D | 0 | 1 | | |
| CIC-2 | D | 0 | 1 | | |
| CIC-3 | D | 0 | 1 | | |
| CIC-4 | D | 0 | 1 | | |
| CIC-5 | D | 0 | 1 | | |
| CIC-6 | D | 0 | 1 | | |
| CRM-1 | D | 2 | 2 | | |
| CRM-2 | D | 2 | 2 | | |
| CRM-3 | D | 2 | 2 | | |
| CRM-4 | D | 2 | 2 | | |
| HIS-1 | D | 2 | 2 | | |
| HIS-2 | D | 0 | 0 | | |
| HIS-3 | D | 2 | 2 | | |
| IMG-1 | U | 0 | 1 | | |
| IMG-2 | U | 0 | 1 | | |
| IMG-3 | U | 0 | 1 | | |
| IMG-4 | U | 0 | 1 | | |
| IMG-5 | U | 0 | 1 | | |
| IMG-6 | U | 0 | 1 | | |
| MON-1 | S | 0 | 1 | | |
| MON-2 | S | 0 | 1 | | |
| MON-3 | S | 0 | 1 | | |
| MON-4 | S | 0 | 1 | | |
| MON-5 | S | 0 | 1 | | |
| MON-6 | S | 0 | 1 | | |
| MON-7 | S | 0 | 1 | | |
| MON-8 | S | 0 | 1 | | |
| NET-1 | S | 0 | 2 | | |
| NET-2 | S | 0 | 2 | | |
| NET-3 | S | 0 | 2 | | |
| NET-4 | S | 0 | 2 | | |
| RTS-1 | U | 0 | 0 | | |
| RTS-2 | U | 0 | 0 | | |
| RTS-3 | U | 0 | 0 | | |
| RTS-4 | U | 0 | 0 | | |
| RTS-5 | U | 0 | 0 | | |
| RTS-6 | U | 0 | 0 | | |
| RTS-7 | U | 0 | 0 | | |
| SCM-1 | D | 0 | 0 | | |
| SCM-2 | D | 0 | 0 | | |
| SCM-3 | D | 0 | 0 | | |
| SCM-4 | D | 0 | 0 | | |

```
Case 2
Exploitability: score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Exposure:       score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Likelihood: ____
Risk level per impact (impact id: level): ____
Reading choices / remarks: ____
```

### Case 3 (stage R3)

- Technique: `ContainerDataFromLocalSystem` (ATT&CK `T1005`).
- Scenario: `BasicContainerSecurityScenario`.
- Impacts of this action in this scenario (static data): `HostSystemFilesExposed_BasicContainerSecurityScenario` with impact rating Moderate.
- Task: weighted exploitability and exposure scores, thresholds, ratings, likelihood, and the risk level for each impact.

| Assumption | Scenario state | Exploitability weight | Exposure weight | E: weight x score | X: weight x score |
|---|---|---|---|---|---|
| AUTH-1 | S | 0 | 3 | | |
| AUTH-2 | D | 0 | 3 | | |
| AUTH-3 | D | 2 | 3 | | |
| CIC-1 | D | 1 | 1 | | |
| CIC-2 | D | 0 | 0 | | |
| CIC-3 | D | 0 | 0 | | |
| CIC-4 | D | 0 | 0 | | |
| CIC-5 | D | 0 | 0 | | |
| CIC-6 | D | 1 | 1 | | |
| CRM-1 | D | 0 | 2 | | |
| CRM-2 | D | 0 | 2 | | |
| CRM-3 | D | 0 | 2 | | |
| CRM-4 | D | 0 | 2 | | |
| HIS-1 | D | 0 | 0 | | |
| HIS-2 | D | 0 | 0 | | |
| HIS-3 | D | 0 | 2 | | |
| IMG-1 | S | 0 | 0 | | |
| IMG-2 | S | 0 | 0 | | |
| IMG-3 | D | 0 | 0 | | |
| IMG-4 | D | 0 | 0 | | |
| IMG-5 | D | 0 | 0 | | |
| IMG-6 | D | 0 | 0 | | |
| MON-1 | S | 0 | 2 | | |
| MON-2 | D | 0 | 2 | | |
| MON-3 | D | 0 | 2 | | |
| MON-4 | D | 0 | 2 | | |
| MON-5 | D | 0 | 2 | | |
| MON-6 | D | 0 | 2 | | |
| MON-7 | D | 0 | 2 | | |
| MON-8 | D | 0 | 2 | | |
| NET-1 | D | 0 | 2 | | |
| NET-2 | S | 0 | 2 | | |
| NET-3 | D | 0 | 2 | | |
| NET-4 | D | 0 | 2 | | |
| RTS-1 | S | 3 | 3 | | |
| RTS-2 | D | 0 | 0 | | |
| RTS-3 | S | 2 | 2 | | |
| RTS-4 | D | 3 | 3 | | |
| RTS-5 | D | 3 | 3 | | |
| RTS-6 | D | 3 | 3 | | |
| RTS-7 | D | 3 | 3 | | |
| SCM-1 | S | 3 | 2 | | |
| SCM-2 | S | 3 | 2 | | |
| SCM-3 | D | 3 | 2 | | |
| SCM-4 | D | 3 | 2 | | |

```
Case 3
Exploitability: score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Exposure:       score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Likelihood: ____
Risk level per impact (impact id: level): ____
Reading choices / remarks: ____
```

### Case 4 (stage R3)

- Technique: `ContainerExploitPublicFacingApp` (ATT&CK `T1190`).
- Scenario: `HybridCloudScenario`.
- Impacts of this action in this scenario (static data): `CompromisedContainerProcess_HybridCloudScenario` with impact rating Critical.
- Task: weighted exploitability and exposure scores, thresholds, ratings, likelihood, and the risk level for each impact.

| Assumption | Scenario state | Exploitability weight | Exposure weight | E: weight x score | X: weight x score |
|---|---|---|---|---|---|
| AUTH-1 | S | 3 | 2 | | |
| AUTH-2 | S | 3 | 2 | | |
| AUTH-3 | U | 3 | 2 | | |
| CIC-1 | S | 1 | 1 | | |
| CIC-2 | U | 1 | 1 | | |
| CIC-3 | U | 1 | 1 | | |
| CIC-4 | U | 1 | 1 | | |
| CIC-5 | U | 1 | 1 | | |
| CIC-6 | U | 1 | 1 | | |
| CRM-1 | U | 1 | 1 | | |
| CRM-2 | U | 1 | 1 | | |
| CRM-3 | U | 1 | 1 | | |
| CRM-4 | U | 1 | 1 | | |
| HIS-1 | U | 1 | 0 | | |
| HIS-2 | U | 0 | 0 | | |
| HIS-3 | U | 0 | 0 | | |
| IMG-1 | S | 1 | 1 | | |
| IMG-2 | U | 1 | 1 | | |
| IMG-3 | U | 1 | 1 | | |
| IMG-4 | U | 1 | 1 | | |
| IMG-5 | U | 1 | 1 | | |
| IMG-6 | U | 1 | 1 | | |
| MON-1 | S | 0 | 2 | | |
| MON-2 | U | 0 | 2 | | |
| MON-3 | U | 0 | 2 | | |
| MON-4 | U | 0 | 2 | | |
| MON-5 | U | 0 | 2 | | |
| MON-6 | U | 0 | 2 | | |
| MON-7 | U | 0 | 2 | | |
| MON-8 | U | 0 | 2 | | |
| NET-1 | S | 2 | 3 | | |
| NET-2 | S | 2 | 3 | | |
| NET-3 | U | 2 | 3 | | |
| NET-4 | U | 2 | 3 | | |
| RTS-1 | S | 0 | 0 | | |
| RTS-2 | U | 0 | 0 | | |
| RTS-3 | U | 0 | 0 | | |
| RTS-4 | U | 0 | 0 | | |
| RTS-5 | U | 0 | 0 | | |
| RTS-6 | U | 0 | 0 | | |
| RTS-7 | U | 0 | 0 | | |
| SCM-1 | S | 1 | 0 | | |
| SCM-2 | U | 1 | 0 | | |
| SCM-3 | U | 1 | 0 | | |
| SCM-4 | U | 1 | 0 | | |

```
Case 4
Exploitability: score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Exposure:       score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Likelihood: ____
Risk level per impact (impact id: level): ____
Reading choices / remarks: ____
```

### Case 5 (stage R3)

- Technique: `ContainerPtraceProcessDiscovery` (ATT&CK `T1057`).
- Scenario: `ProductionScenario`.
- Impacts of this action in this scenario (static data): `HostProcessInformationDisclosure_ProductionScenario` with impact rating Moderate.
- Task: weighted exploitability and exposure scores, thresholds, ratings, likelihood, and the risk level for each impact.

| Assumption | Scenario state | Exploitability weight | Exposure weight | E: weight x score | X: weight x score |
|---|---|---|---|---|---|
| AUTH-1 | S | 0 | 2 | | |
| AUTH-2 | S | 0 | 2 | | |
| AUTH-3 | S | 0 | 2 | | |
| CIC-1 | S | 0 | 2 | | |
| CIC-2 | S | 0 | 2 | | |
| CIC-3 | S | 0 | 2 | | |
| CIC-4 | S | 0 | 2 | | |
| CIC-5 | S | 0 | 2 | | |
| CIC-6 | S | 0 | 2 | | |
| CRM-1 | S | 0 | 2 | | |
| CRM-2 | S | 0 | 2 | | |
| CRM-3 | S | 0 | 2 | | |
| CRM-4 | S | 0 | 2 | | |
| HIS-1 | S | 0 | 0 | | |
| HIS-2 | S | 0 | 0 | | |
| HIS-3 | S | 0 | 1 | | |
| IMG-1 | S | 0 | 0 | | |
| IMG-2 | S | 0 | 0 | | |
| IMG-3 | S | 0 | 0 | | |
| IMG-4 | S | 0 | 0 | | |
| IMG-5 | S | 0 | 0 | | |
| IMG-6 | S | 0 | 0 | | |
| MON-1 | S | 0 | 1 | | |
| MON-2 | S | 0 | 1 | | |
| MON-3 | S | 0 | 1 | | |
| MON-4 | S | 0 | 1 | | |
| MON-5 | S | 0 | 1 | | |
| MON-6 | S | 0 | 1 | | |
| MON-7 | S | 0 | 1 | | |
| MON-8 | S | 0 | 1 | | |
| NET-1 | S | 0 | 2 | | |
| NET-2 | S | 0 | 2 | | |
| NET-3 | S | 0 | 2 | | |
| NET-4 | S | 0 | 2 | | |
| RTS-1 | S | 0 | 0 | | |
| RTS-2 | S | 0 | 0 | | |
| RTS-3 | S | 0 | 0 | | |
| RTS-4 | S | 0 | 0 | | |
| RTS-5 | S | 0 | 0 | | |
| RTS-6 | S | 0 | 0 | | |
| RTS-7 | S | 0 | 0 | | |
| SCM-1 | S | 0 | 0 | | |
| SCM-2 | S | 0 | 0 | | |
| SCM-3 | S | 0 | 0 | | |
| SCM-4 | S | 0 | 0 | | |

```
Case 5
Exploitability: score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Exposure:       score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Likelihood: ____
Risk level per impact (impact id: level): ____
Reading choices / remarks: ____
```

### Case 6 (stage R3)

- Technique: `ContainerKernelModuleLoading` (ATT&CK `T1547.006`).
- Scenario: `HardenedScenario`.
- Impacts of this action in this scenario (static data): `KernelIntegrityCompromise_HardenedScenario` with impact rating Disastrous; `RootkitPersistence_HardenedScenario` with impact rating Disastrous.
- Task: weighted exploitability and exposure scores, thresholds, ratings, likelihood, and the risk level for each impact.

| Assumption | Scenario state | Exploitability weight | Exposure weight | E: weight x score | X: weight x score |
|---|---|---|---|---|---|
| AUTH-1 | U | 0 | 2 | | |
| AUTH-2 | U | 0 | 2 | | |
| AUTH-3 | U | 0 | 2 | | |
| CIC-1 | U | 1 | 1 | | |
| CIC-2 | U | 1 | 1 | | |
| CIC-3 | U | 1 | 1 | | |
| CIC-4 | U | 1 | 1 | | |
| CIC-5 | U | 1 | 1 | | |
| CIC-6 | U | 1 | 1 | | |
| CRM-1 | U | 1 | 0 | | |
| CRM-2 | U | 1 | 0 | | |
| CRM-3 | U | 1 | 0 | | |
| CRM-4 | U | 1 | 0 | | |
| HIS-1 | U | 0 | 0 | | |
| HIS-2 | U | 0 | 0 | | |
| HIS-3 | U | 0 | 2 | | |
| IMG-1 | S | 2 | 2 | | |
| IMG-2 | U | 2 | 2 | | |
| IMG-3 | U | 2 | 2 | | |
| IMG-4 | U | 2 | 2 | | |
| IMG-5 | U | 2 | 2 | | |
| IMG-6 | U | 2 | 2 | | |
| MON-1 | U | 0 | 2 | | |
| MON-2 | U | 0 | 2 | | |
| MON-3 | U | 0 | 2 | | |
| MON-4 | U | 0 | 2 | | |
| MON-5 | U | 0 | 2 | | |
| MON-6 | U | 0 | 2 | | |
| MON-7 | U | 0 | 2 | | |
| MON-8 | U | 0 | 2 | | |
| NET-1 | S | 0 | 2 | | |
| NET-2 | S | 0 | 2 | | |
| NET-3 | U | 0 | 2 | | |
| NET-4 | U | 0 | 2 | | |
| RTS-1 | S | 2 | 0 | | |
| RTS-2 | S | 0 | 0 | | |
| RTS-3 | S | 0 | 0 | | |
| RTS-4 | U | 3 | 0 | | |
| RTS-5 | U | 0 | 0 | | |
| RTS-6 | U | 0 | 0 | | |
| RTS-7 | U | 0 | 0 | | |
| SCM-1 | U | 0 | 0 | | |
| SCM-2 | U | 0 | 0 | | |
| SCM-3 | U | 0 | 0 | | |
| SCM-4 | U | 0 | 0 | | |

```
Case 6
Exploitability: score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Exposure:       score ____  total weight ____  one-third ____  two-thirds ____  rating ____
Likelihood: ____
Risk level per impact (impact id: level): ____
Reading choices / remarks: ____
```

### Case 7 (stage R2)

- Evaluated deployment profile: Satisfied: AUTH-1, AUTH-2, NET-2, RTS-3, SCM-1; all other assumptions Unknown.
- Task: points and exact matches of every scenario (worksheet W1 gives the scenario states), the selected scenario, and the stage of the selection rule that decided it.

| Scenario code | Scenario | Points | Exact matches |
|---|---|---|---|
| S01 | BasicScenario | | |
| S02 | HardenedScenario | | |
| S03 | MixedScenario | | |
| S04 | AirGappedScenario | | |
| S05 | BalancedContainerSecurityScenario | | |
| S06 | BasicContainerSecurityScenario | | |
| S07 | CICDSecurityScenario | | |
| S08 | CISCompliantScenario | | |
| S09 | DevelopmentScenario | | |
| S10 | EdgeComputingScenario | | |
| S11 | HighRiskScenario | | |
| S12 | HybridCloudScenario | | |
| S13 | ImageSecurityFocusedScenario | | |
| S14 | MicroservicesScenario | | |
| S15 | NISTCompliantScenario | | |
| S16 | NetworkHardenedScenario | | |
| S17 | OWASPCheatSheetCompliantScenario | | |
| S18 | OWASPTop10CompliantScenario | | |
| S19 | OutdatedContainersScenario | | |
| S20 | ProductionScenario | | |
| S21 | RapidPrototypeScenario | | |
| S22 | RuntimeHardenedScenario | | |

```
Case 7
Highest total score: ____  scenarios with that score: ____
Highest exact-match count among them: ____  scenarios with that count: ____
Selected scenario: ____  decided at stage (total / exact matches / order): ____
Reading choices / remarks: ____
```

Deployment state of each assumption (for convenience):

| AUTH-1 | AUTH-2 | AUTH-3 | CIC-1 | CIC-2 | CIC-3 | CIC-4 | CIC-5 | CIC-6 | CRM-1 | CRM-2 | CRM-3 | CRM-4 | HIS-1 | HIS-2 | HIS-3 | IMG-1 | IMG-2 | IMG-3 | IMG-4 | IMG-5 | IMG-6 | MON-1 | MON-2 | MON-3 | MON-4 | MON-5 | MON-6 | MON-7 | MON-8 | NET-1 | NET-2 | NET-3 | NET-4 | RTS-1 | RTS-2 | RTS-3 | RTS-4 | RTS-5 | RTS-6 | RTS-7 | SCM-1 | SCM-2 | SCM-3 | SCM-4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S | S | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | S | U | U | U | U | S | U | U | U | U | S | U | U | U |

### Case 8 (stage R2)

- Evaluated deployment profile: Satisfied: CIC-1, MON-6, NET-1, RTS-1, RTS-5, SCM-1; Dissatisfied: RTS-3; all other assumptions Unknown.
- Task: points and exact matches of every scenario (worksheet W1 gives the scenario states), the selected scenario, and the stage of the selection rule that decided it.

| Scenario code | Scenario | Points | Exact matches |
|---|---|---|---|
| S01 | BasicScenario | | |
| S02 | HardenedScenario | | |
| S03 | MixedScenario | | |
| S04 | AirGappedScenario | | |
| S05 | BalancedContainerSecurityScenario | | |
| S06 | BasicContainerSecurityScenario | | |
| S07 | CICDSecurityScenario | | |
| S08 | CISCompliantScenario | | |
| S09 | DevelopmentScenario | | |
| S10 | EdgeComputingScenario | | |
| S11 | HighRiskScenario | | |
| S12 | HybridCloudScenario | | |
| S13 | ImageSecurityFocusedScenario | | |
| S14 | MicroservicesScenario | | |
| S15 | NISTCompliantScenario | | |
| S16 | NetworkHardenedScenario | | |
| S17 | OWASPCheatSheetCompliantScenario | | |
| S18 | OWASPTop10CompliantScenario | | |
| S19 | OutdatedContainersScenario | | |
| S20 | ProductionScenario | | |
| S21 | RapidPrototypeScenario | | |
| S22 | RuntimeHardenedScenario | | |

```
Case 8
Highest total score: ____  scenarios with that score: ____
Highest exact-match count among them: ____  scenarios with that count: ____
Selected scenario: ____  decided at stage (total / exact matches / order): ____
Reading choices / remarks: ____
```

Deployment state of each assumption (for convenience):

| AUTH-1 | AUTH-2 | AUTH-3 | CIC-1 | CIC-2 | CIC-3 | CIC-4 | CIC-5 | CIC-6 | CRM-1 | CRM-2 | CRM-3 | CRM-4 | HIS-1 | HIS-2 | HIS-3 | IMG-1 | IMG-2 | IMG-3 | IMG-4 | IMG-5 | IMG-6 | MON-1 | MON-2 | MON-3 | MON-4 | MON-5 | MON-6 | MON-7 | MON-8 | NET-1 | NET-2 | NET-3 | NET-4 | RTS-1 | RTS-2 | RTS-3 | RTS-4 | RTS-5 | RTS-6 | RTS-7 | SCM-1 | SCM-2 | SCM-3 | SCM-4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| U | U | U | S | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | U | S | U | U | S | U | U | U | S | U | D | U | S | U | U | S | U | U | U |

### Case 9 (stage R1)

- Traits present: `cap_drop_all`, `cap_add_CAP_NET_ADMIN`, `read_only_filesystem`, `dockerfile_analyzed`, `host_pid`, `privileged_port`.
- Overrides: `CIC` = Satisfied, `CIC-5` = Dissatisfied, `IMG-1` = Satisfied, `RTS-2` = Dissatisfied.
- Task: the evaluated state of all 45 assumptions.
- Verification relations in the snapshot (all assumptions that have one):

| Assumption | Verifiable by presence of | Verifiable by absence of |
|---|---|---|
| IMG-1 | `dockerfile_no_findings` | - |
| NET-1 | - | `external_network` |
| NET-2 | `host-level_firewall` | - |
| RTS-1 | `non-root_user` | - |
| RTS-2 | `read_only_filesystem` | - |
| RTS-3 | `cap_drop_all` | `cap_add_CAP_NET_ADMIN`, `cap_add_CAP_SYS_ADMIN` |

| Assumption | Description | State | Origin (trait / override / default) |
|---|---|---|---|
| AUTH-1 | Authentication for exposed container APIs is enforced | | |
| AUTH-2 | Role-based access control is used for orchestration and container management | | |
| AUTH-3 | Access to container management interfaces (e.g., Docker socket) is restricted | | |
| CIC-1 | The CI/CD pipeline for the app is secured (regarding code repositories, build environments, secrets, vulnerabilities, signing, auditing ...) | | |
| CIC-2 | SBOMs are used for the app to track code dependencies | | |
| CIC-3 | Code reviews and automated testing of the app are enforced | | |
| CIC-4 | Third-party components used by the app are validated | | |
| CIC-5 | The CI/CD pipeline for the app enables reproducible builds | | |
| CIC-6 | Apps for development and production are not deployed in the same environment | | |
| CRM-1 | Regular risk assessments of apps and host devices are performed | | |
| CRM-2 | The operation's asset inventory is maintained | | |
| CRM-3 | Container security policies along the app lifecycle are documented and enforced | | |
| CRM-4 | Periodic audits and reviews of apps and host devices are conducted | | |
| HIS-1 | The container runtime on the host device is up to date | | |
| HIS-2 | The host device is deployed as an immutable infrastructure (e.g. read-only file system) | | |
| HIS-3 | The host device is monitored for unauthorized changes | | |
| IMG-1 | App images are scanned for vulnerabilities | | |
| IMG-2 | App uses minimal base images | | |
| IMG-3 | App images are signed and verified | | |
| IMG-4 | Dockerfiles of the app pin the base image version | | |
| IMG-5 | App images are rebuilt and updated regularly | | |
| IMG-6 | Device orchestration only uses trusted image registries | | |
| MON-1 | Container-level logging is enabled | | |
| MON-2 | Processes on the host device are monitored for anomalous behavior | | |
| MON-3 | Runtime security tools (e.g. Falco, Trivy) are used | | |
| MON-4 | Incident response procedures are implemented | | |
| MON-5 | Logs are centralized and protected | | |
| MON-6 | Decoy containers (honeypots) are deployed on the device to detect malicious activity | | |
| MON-7 | Container API calls and orchestration events are monitored for anomalies | | |
| MON-8 | Alerts are triggered for unauthorized access attempts to container registries or APIs | | |
| NET-1 | App container networks are segmented | | |
| NET-2 | Host-level firewall rules and network policies are applied | | |
| NET-3 | Inter-container communication is encrypted | | |
| NET-4 | Ingress/egress controls for containers are implemented | | |
| RTS-1 | App containers are run as non-root user | | |
| RTS-2 | App containers use read-only file systems | | |
| RTS-3 | App containers are deployed with minimal Linux capabilities | | |
| RTS-4 | Seccomp is implemented on the device | | |
| RTS-5 | AppArmor is implemented on the device | | |
| RTS-6 | SELinux is implemented on the device | | |
| RTS-7 | App containers have minimal access to host resources | | |
| SCM-1 | Secure secrets management tools (e.g. vaults or secrets manager) are used | | |
| SCM-2 | Apps do not contain any hardcoded secrets | | |
| SCM-3 | Secrets at rest and in transit are encrypted | | |
| SCM-4 | Automatic secret rotation and revocation policies are implemented | | |

```
Case 9
Reading choices / remarks: ____
```

### Case 10 (stages R4 and R5)

- Traits present: `host_pid`, `cap_add_CAP_SYS_PTRACE`, `cap_add_CAP_NET_ADMIN`, `privileged_port`, `layer2_network`.
- Evaluated assumption states: the result of case 9.
- Task part A: which of the 15 techniques have an attack action that applies (stage R4).

| Technique | Required traits | Applies (yes/no) |
|---|---|---|
| ContainerCgroupDoS | `host_cgroup` | |
| ContainerCgroupResourceHijacking | `host_cgroup` | |
| ContainerDataFromLocalSystem | `privileged_host_volume` | |
| ContainerExploitPublicFacingApp | `external_network` | |
| ContainerFirewallDisable | `cap_add_CAP_NET_ADMIN`, `host_network` | |
| ContainerKernelModuleLoading | `cap_add_CAP_SYS_MODULE` | |
| ContainerLayer2MitM | `layer2_network` | |
| ContainerNetworkBridgeEvasion | `cap_add_CAP_NET_ADMIN`, `host_network` | |
| ContainerOTNetworkAttack | `layer2_network` | |
| ContainerPrivilegedPortNetworkDoS | `cap_add_CAP_NET_BIND_SERVICE`, `privileged_port` | |
| ContainerPrivilegedPortServiceImpersonation | `cap_add_CAP_NET_BIND_SERVICE`, `privileged_port` | |
| ContainerPrivilegedPortTrafficCapture | `cap_add_CAP_NET_BIND_SERVICE`, `privileged_port` | |
| ContainerPtraceInjection | `cap_add_CAP_SYS_PTRACE`, `host_pid` | |
| ContainerPtraceProcessDiscovery | `cap_add_CAP_SYS_PTRACE`, `host_pid` | |
| ContainerSystemAdminEscape | `cap_add_CAP_SYS_ADMIN` | |

- Task part B: the treatments listed for the risk of technique `ContainerPtraceProcessDiscovery` (stage R5), with their exploitability and exposure weights. The treatment links of a risk are the treatments addressing assumptions that have a positive weight in either rule of the technique.

| Assumption | State (from case 9) | Exploitability weight | Exposure weight | Treatment addressing it | Linked (yes/no) | Retained (yes/no) |
|---|---|---|---|---|---|---|
| AUTH-1 | | 0 | 2 | Enforce API Authentication | | |
| AUTH-2 | | 0 | 2 | Implement RBAC | | |
| AUTH-3 | | 0 | 2 | Restrict Management Access | | |
| CIC-1 | | 0 | 2 | Secure CI/CD Pipeline | | |
| CIC-2 | | 0 | 2 | Use SBOMs | | |
| CIC-3 | | 0 | 2 | Enforce Code Reviews And Testing | | |
| CIC-4 | | 0 | 2 | Validate Third Party Components | | |
| CIC-5 | | 0 | 2 | Enable Reproducible Builds | | |
| CIC-6 | | 0 | 2 | Separate Development Production | | |
| CRM-1 | | 0 | 2 | Perform Regular Risk Assessments | | |
| CRM-2 | | 0 | 2 | Maintain Asset Inventory | | |
| CRM-3 | | 0 | 2 | Document Security Policies | | |
| CRM-4 | | 0 | 2 | Conduct Periodic Audits | | |
| HIS-1 | | 0 | 0 | Update Container Runtime | | |
| HIS-2 | | 0 | 0 | Deploy Immutable Infrastructure | | |
| HIS-3 | | 0 | 1 | Monitor Host For Changes | | |
| IMG-1 | | 0 | 0 | Scan Container Images | | |
| IMG-2 | | 0 | 0 | Use Minimal Base Images | | |
| IMG-3 | | 0 | 0 | Sign And Verify Images | | |
| IMG-4 | | 0 | 0 | Pin Base Image Versions | | |
| IMG-5 | | 0 | 0 | Rebuild Images Regularly | | |
| IMG-6 | | 0 | 0 | Use Trusted Registries | | |
| MON-1 | | 0 | 1 | Enable Container Logging | | |
| MON-2 | | 0 | 1 | Monitor Process Behavior | | |
| MON-3 | | 0 | 1 | Use Runtime Security Tools | | |
| MON-4 | | 0 | 1 | Implement Incident Response | | |
| MON-5 | | 0 | 1 | Centralize And Protect Logs | | |
| MON-6 | | 0 | 1 | Deploy Decoy Containers | | |
| MON-7 | | 0 | 1 | Monitor API And Orchestration | | |
| MON-8 | | 0 | 1 | Alert Unauthorized Access | | |
| NET-1 | | 0 | 2 | Segment Networks | | |
| NET-2 | | 0 | 2 | Configure Host Firewall | | |
| NET-3 | | 0 | 2 | Encrypt Inter Container Communication | | |
| NET-4 | | 0 | 2 | Implement Ingress Egress Controls | | |
| RTS-1 | | 0 | 0 | Run As Non Root User | | |
| RTS-2 | | 0 | 0 | Enable Read Only Filesystem | | |
| RTS-3 | | 0 | 0 | Minimize Capabilities | | |
| RTS-4 | | 0 | 0 | Implement Seccomp | | |
| RTS-5 | | 0 | 0 | Implement App Armor | | |
| RTS-6 | | 0 | 0 | Implement SELinux | | |
| RTS-7 | | 0 | 0 | Minimize Host Resource Access | | |
| SCM-1 | | 0 | 0 | Use Secure Secrets Management | | |
| SCM-2 | | 0 | 0 | Prohibit Hardcoded Secrets | | |
| SCM-3 | | 0 | 0 | Encrypt Secrets | | |
| SCM-4 | | 0 | 0 | Implement Secret Rotation | | |

```
Case 10
Reading choices / remarks: ____
```
