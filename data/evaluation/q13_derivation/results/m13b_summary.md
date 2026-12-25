# M1.3b Results: Unknown Rates of the Assumption States

Evaluated image `thesis-factsheet-example:c4936bd`; no overrides unless stated. The corpus rows are the development pilot (not headline evidence). Platform files are added at the final run (aggregate only). A state is *derived* when it is Satisfied or Dissatisfied without an override.

## Overview

| Set | Services | Unknown share of all states | Unknown per service (min, median, max) | Services below 41 Unknown | Services with at least one derived state | Services with a derived state other than NET-1 Dissatisfied |
|---|---|---|---|---|---|---|
| Public corpus, development pilot, headline sample | 434 | 96.2% | 42, 44.0, 44 | 0 | 434/434 (100.0%) | 181/434 (41.7%) |
| Public corpus, development pilot, all files | 841 | 96.0% | 42, 44, 44 | 0 | 841/841 (100.0%) | 382/841 (45.4%) |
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
| Public corpus, development pilot, headline sample | 1302/1302 (100.0%) | 2604/2604 (100.0%) | 1736/1736 (100.0%) | 1302/1302 (100.0%) | 2604/2604 (100.0%) | 3472/3472 (100.0%) | 1302/1736 (75.0%) | 2731/3038 (89.9%) | 1736/1736 (100.0%) |
| Public corpus, development pilot, all files | 2523/2523 (100.0%) | 5046/5046 (100.0%) | 3364/3364 (100.0%) | 2523/2523 (100.0%) | 5046/5046 (100.0%) | 6728/6728 (100.0%) | 2523/3364 (75.0%) | 5220/5887 (88.7%) | 3364/3364 (100.0%) |
| Q1.1 base fixtures F1--F5 | 15/15 (100.0%) | 30/30 (100.0%) | 20/20 (100.0%) | 15/15 (100.0%) | 30/30 (100.0%) | 40/40 (100.0%) | 15/20 (75.0%) | 25/35 (71.4%) | 20/20 (100.0%) |
| Trait-oracle fixtures (555 files) | 1833/1833 (100.0%) | 3666/3666 (100.0%) | 2444/2444 (100.0%) | 1833/1833 (100.0%) | 3666/3666 (100.0%) | 4888/4888 (100.0%) | 1833/2444 (75.0%) | 4248/4277 (99.3%) | 2444/2444 (100.0%) |
| Chapter 5 example, Compose only, no overrides | 3/3 (100.0%) | 6/6 (100.0%) | 4/4 (100.0%) | 3/3 (100.0%) | 6/6 (100.0%) | 8/8 (100.0%) | 3/4 (75.0%) | 5/7 (71.4%) | 4/4 (100.0%) |
| Chapter 5 example, Compose and Dockerfile, no overrides | 3/3 (100.0%) | 6/6 (100.0%) | 4/4 (100.0%) | 3/3 (100.0%) | 6/6 (100.0%) | 8/8 (100.0%) | 3/4 (75.0%) | 5/7 (71.4%) | 4/4 (100.0%) |
| Chapter 5 example, with its overrides | 3/3 (100.0%) | 0/6 (0.0%) | 4/4 (100.0%) | 3/3 (100.0%) | 0/6 (0.0%) | 8/8 (100.0%) | 2/4 (50.0%) | 4/7 (57.1%) | 4/4 (100.0%) |

## States Derived Without Overrides (assumption: state counts)

- Public corpus, development pilot, headline sample: NET-1 Dissatisfied 432, Satisfied 2; RTS-1 Satisfied 130; RTS-2 Satisfied 175; RTS-3 Dissatisfied 2
- Public corpus, development pilot, all files: NET-1 Dissatisfied 839, Satisfied 2; RTS-1 Satisfied 290; RTS-2 Satisfied 375; RTS-3 Dissatisfied 2
- Q1.1 base fixtures F1--F5: NET-1 Dissatisfied 3, Satisfied 2; RTS-1 Satisfied 3; RTS-2 Satisfied 2; RTS-3 Dissatisfied 1, Satisfied 4
- Trait-oracle fixtures (555 files): NET-1 Dissatisfied 560, Satisfied 51; RTS-1 Satisfied 7; RTS-2 Satisfied 2; RTS-3 Dissatisfied 10, Satisfied 10

## Corpus Pilot per Repository

Share of services with a derived state other than NET-1 Dissatisfied, per repository: min 0.0%, median 0.0%, max 96.4% over 20 repositories; repositories with no such service: 13.
