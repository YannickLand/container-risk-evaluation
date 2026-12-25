# Platform Files: Treatment Chain (M2.2a, M2.2c)

Aggregate figures for the platform files (confidential; no file, service, or image names). The evaluated image is `thesis-factsheet-example:c4936bd`; the scripts are those of the held-out run with the platform files in place of the public corpus. Every file counts as a headline file; rows that repeat the same files are marked.


Evaluated image `thesis-factsheet-example:c4936bd`. An *action* is a reported attack action of a service; a *risk* is an action with one of its impacts; treatments are counted as listed in the factsheet after pruning. Corpus rows are the platform files; treatment lists of corpus services reflect an under-specified context and are not risk findings.

## M2.2a Chain Completeness

| Set | Services | Actions | Actions with at least one treatment | Listed treatments | With addressed assumption | With state | With both weights | With both effect descriptions |
|---|---|---|---|---|---|---|---|---|
| F1, 22 scenario profiles and all-Unknown (sweep) | 23 | 138 | 132/138 (95.7%) | 3137 | 3137/3137 (100.0%) | 3137/3137 (100.0%) | 3137/3137 (100.0%) | 3137/3137 (100.0%) |
| F1, Q2.1 tool sample (all runs) | 4065 | 24390 | 24377/24390 (99.9%) | 553402 | 553402/553402 (100.0%) | 553402/553402 (100.0%) | 553402/553402 (100.0%) | 553402/553402 (100.0%) |
| Platform files, all files (no overrides) | 200 | 226 | 226/226 (100.0%) | 8031 | 8031/8031 (100.0%) | 8031/8031 (100.0%) | 8031/8031 (100.0%) | 8031/8031 (100.0%) |
| Platform files, all files (repeated row) (no overrides) | 200 | 226 | 226/226 (100.0%) | 8031 | 8031/8031 (100.0%) | 8031/8031 (100.0%) | 8031/8031 (100.0%) | 8031/8031 (100.0%) |
| Fixtures F1--F5, no overrides | 9 | 26 | 26/26 (100.0%) | 859 | 859/859 (100.0%) | 859/859 (100.0%) | 859/859 (100.0%) | 859/859 (100.0%) |
| Chapter 5 example, with its overrides | 1 | 6 | 6/6 (100.0%) | 143 | 143/143 (100.0%) | 143/143 (100.0%) | 143/143 (100.0%) | 143/143 (100.0%) |

Implementing trait and guideline coverage over the 45 treatments: see `m22_guidance_summary.md`.

## M2.2b Filtering Rule Check (Q2.1 tool sample)

Expected treatment set per risk (action and impact) = treatments of the risk in the matched scenario minus those addressing a Satisfied assumption in the deployment's states (independent calculator). Risks compared: 24390; listed set equals expected set: 24390/24390 (100.0%).

Risks in which the deployment-state rule and a matched-profile rule (states of the matched scenario instead of the deployment's) give different sets: 24024; the tool equals the deployment-state rule in 24024/24024 (100.0%) and the matched-profile rule in 0/24024 (0.0%) of them.

The factsheet has no field or text on pruned treatments; the treatments removed are absent (see the share of the export list pruned below).

## M2.2c Proportionality (List Burden)

| Set | Treatments per action (min, median, mean, max) | Treatments per service, deduplicated (min, median, mean, max) | Listed treatments with non-zero total weight | Lists in export order | Lists with unequal weights sorted by weight | Share of the export list pruned |
|---|---|---|---|---|---|---|
| F1, 22 scenario profiles and all-Unknown (sweep) | 0, 23.5, 22.7, 37 | 0, 35, 30.3, 45 | 3137/3137 (100.0%) | 138/138 (100.0%) | 10/130 (7.7%) | 1509/4646 (32.5%) |
| F1, Q2.1 tool sample (all runs) | 0, 23.0, 22.7, 37 | 0, 31, 30.3, 45 | 553402/553402 (100.0%) | 24390/24390 (100.0%) | 1365/23891 (5.7%) | 267728/821130 (32.6%) |
| Platform files, all files (no overrides) | 25, 36.0, 35.5, 45 | 0, 36.0, 35.9, 45 | 8031/8031 (100.0%) | 226/226 (100.0%) | 0/226 (0.0%) | 17/8048 (0.2%) |
| Platform files, all files (repeated row) (no overrides) | 25, 36.0, 35.5, 45 | 0, 36.0, 35.9, 45 | 8031/8031 (100.0%) | 226/226 (100.0%) | 0/226 (0.0%) | 17/8048 (0.2%) |
| Fixtures F1--F5, no overrides | 25, 33.0, 33.0, 44 | 0, 36, 29.6, 44 | 859/859 (100.0%) | 26/26 (100.0%) | 0/26 (0.0%) | 22/881 (2.5%) |
| Chapter 5 example, with its overrides | 21, 24.0, 23.8, 28 | 32, 32, 32.0, 32 | 143/143 (100.0%) | 6/6 (100.0%) | 0/6 (0.0%) | 59/202 (29.2%) |
