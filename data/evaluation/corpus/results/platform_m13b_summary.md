# Platform Files: Unknown Rates (M1.3b)

Aggregate figures for the platform files (confidential; no file, service, or image names). The evaluated image is `thesis-factsheet-example:c4936bd`; the scripts are those of the held-out run with the platform files in place of the public corpus. Every file counts as a headline file; rows that repeat the same files are marked.


Evaluated image `thesis-factsheet-example:c4936bd`; no overrides unless stated. The corpus rows are the platform files. Platform files are added at the final run (aggregate only). A state is *derived* when it is Satisfied or Dissatisfied without an override.

## Overview

| Set | Services | Unknown share of all states | Unknown per service (min, median, max) | Services below 41 Unknown | Services with at least one derived state | Services with a derived state other than NET-1 Dissatisfied |
|---|---|---|---|---|---|---|
| Platform files, all files | 200 | 97.2% | 41, 44.0, 44 | 0 | 200/200 (100.0%) | 46/200 (23.0%) |
| Platform files, all files (repeated row) | 200 | 97.2% | 41, 44.0, 44 | 0 | 200/200 (100.0%) | 46/200 (23.0%) |
| Q1.1 base fixtures F1--F5 | 5 | 93.3% | 41, 42, 43 | 0 | 5/5 (100.0%) | 5/5 (100.0%) |
| Trait-oracle fixtures (555 files) | 611 | 97.7% | 41, 44, 44 | 0 | 611/611 (100.0%) | 77/611 (12.6%) |
| Chapter 5 example, Compose only, no overrides | 1 | 93.3% | 42, 42, 42 | 0 | 1/1 (100.0%) | 1/1 (100.0%) |
| Chapter 5 example, Compose and Dockerfile, no overrides | 1 | 93.3% | 42, 42, 42 | 0 | 1/1 (100.0%) | 1/1 (100.0%) |
| Chapter 5 example, with its overrides | 1 | 62.2% | 28, 28, 28 | 1 | 1/1 (100.0%) | 1/1 (100.0%) |

NET-1 is Dissatisfied for every service on the default network, so the second-to-last column is trivially high; the last column counts services whose artefact evidence derives a state beyond that default.

The card expects at least 41 of 45 states Unknown for Compose-only inputs, because at most four assumptions have a Compose detector; sets with overrides or a Dockerfile are shown for comparison.

## Unknown by Category

| Set | AUTH | CIC | CRM | HIS | IMG | MON | NET | RTS | SCM |
|---|---|---|---|---|---|---|---|---|---|
| Platform files, all files | 600/600 (100.0%) | 1200/1200 (100.0%) | 800/800 (100.0%) | 600/600 (100.0%) | 1200/1200 (100.0%) | 1600/1600 (100.0%) | 600/800 (75.0%) | 1344/1400 (96.0%) | 800/800 (100.0%) |
| Platform files, all files (repeated row) | 600/600 (100.0%) | 1200/1200 (100.0%) | 800/800 (100.0%) | 600/600 (100.0%) | 1200/1200 (100.0%) | 1600/1600 (100.0%) | 600/800 (75.0%) | 1344/1400 (96.0%) | 800/800 (100.0%) |
| Q1.1 base fixtures F1--F5 | 15/15 (100.0%) | 30/30 (100.0%) | 20/20 (100.0%) | 15/15 (100.0%) | 30/30 (100.0%) | 40/40 (100.0%) | 15/20 (75.0%) | 25/35 (71.4%) | 20/20 (100.0%) |
| Trait-oracle fixtures (555 files) | 1833/1833 (100.0%) | 3666/3666 (100.0%) | 2444/2444 (100.0%) | 1833/1833 (100.0%) | 3666/3666 (100.0%) | 4888/4888 (100.0%) | 1833/2444 (75.0%) | 4248/4277 (99.3%) | 2444/2444 (100.0%) |
| Chapter 5 example, Compose only, no overrides | 3/3 (100.0%) | 6/6 (100.0%) | 4/4 (100.0%) | 3/3 (100.0%) | 6/6 (100.0%) | 8/8 (100.0%) | 3/4 (75.0%) | 5/7 (71.4%) | 4/4 (100.0%) |
| Chapter 5 example, Compose and Dockerfile, no overrides | 3/3 (100.0%) | 6/6 (100.0%) | 4/4 (100.0%) | 3/3 (100.0%) | 6/6 (100.0%) | 8/8 (100.0%) | 3/4 (75.0%) | 5/7 (71.4%) | 4/4 (100.0%) |
| Chapter 5 example, with its overrides | 3/3 (100.0%) | 0/6 (0.0%) | 4/4 (100.0%) | 3/3 (100.0%) | 0/6 (0.0%) | 8/8 (100.0%) | 2/4 (50.0%) | 4/7 (57.1%) | 4/4 (100.0%) |

## States Derived Without Overrides (assumption: state counts)

- Platform files, all files: NET-1 Dissatisfied 195, Satisfied 5; RTS-1 Satisfied 5; RTS-2 Satisfied 11; RTS-3 Dissatisfied 7, Satisfied 33
- Platform files, all files (repeated row): NET-1 Dissatisfied 195, Satisfied 5; RTS-1 Satisfied 5; RTS-2 Satisfied 11; RTS-3 Dissatisfied 7, Satisfied 33
- Q1.1 base fixtures F1--F5: NET-1 Dissatisfied 3, Satisfied 2; RTS-1 Satisfied 3; RTS-2 Satisfied 2; RTS-3 Dissatisfied 1, Satisfied 4
- Trait-oracle fixtures (555 files): NET-1 Dissatisfied 560, Satisfied 51; RTS-1 Satisfied 7; RTS-2 Satisfied 2; RTS-3 Dissatisfied 10, Satisfied 10
