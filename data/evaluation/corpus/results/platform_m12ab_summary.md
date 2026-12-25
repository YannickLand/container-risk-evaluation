# Platform Files: Traceable Rationale (M1.2a, M1.2b)

Aggregate figures for the platform files (confidential; no file, service, or image names). The evaluated image is `thesis-factsheet-example:c4936bd`; the scripts are those of the held-out run with the platform files in place of the public corpus. Every file counts as a headline file; rows that repeat the same files are marked.


Evaluated image `thesis-factsheet-example:c4936bd`. *Resolvable from the factsheet alone* means that the information that the layer links to is contained in the factsheet. Corpus rows are the platform files.

## M1.2a Link Completeness

| Set | L1 actions with all required traits listed and present | L2 traits with service and key | L2 traits from the Docker default set | L2 Dockerfile traits with line | L3 derived states reproduced by the listed verifier traits | L4 scenario profile listed | L4 fit score listed | L6 treatments with assumption, state, weights |
|---|---|---|---|---|---|---|---|---|
| Platform files, all files (no overrides) | 226/226 (100.0%) | 991/3257 (30.4%) | 2266/3257 (69.6%) | 0/0 | 256/256 (100.0%) | 200/200 (100.0%) | 0/200 (0.0%) | 8031/8031 (100.0%) |
| F1--F5, no overrides | 26/26 (100.0%) | 61/102 (59.8%) | 41/102 (40.2%) | 0/0 | 24/24 (100.0%) | 9/9 (100.0%) | 0/9 (0.0%) | 859/859 (100.0%) |
| Chapter 5 example, with its overrides | 6/6 (100.0%) | 8/10 (80.0%) | 0/10 (0.0%) | 1/2 (50.0%) | 3/5 (60.0%) | 1/1 (100.0%) | 0/1 (0.0%) | 143/143 (100.0%) |
| Q2.1 sweep on F1 (complete overrides) | 138/138 (100.0%) | 184/184 (100.0%) | 0/184 (0.0%) | 0/0 | 29/100 (29.0%) | 23/23 (100.0%) | 0/23 (0.0%) | 3137/3137 (100.0%) |
| M1.3a probes (no overrides) | 38/38 (100.0%) | 55/547 (10.1%) | 475/547 (86.8%) | 3/17 (17.6%) | 56/56 (100.0%) | 39/39 (100.0%) | 0/39 (0.0%) | 1361/1361 (100.0%) |

Source-location granularity of the Compose traits: service and key are given (a trait cites the service and the Compose key with its value); the file name and the line are never given. Traits derived from Docker's default capability set (`cap_add_CAP_*` without a `cap_add` key) cite no location in the file; Dockerfile traits carry rule, lines, and messages. Cited service and key exist in the input file (checked where the input file is available): Platform files, all files (no overrides): 981/991 (99.0%), F1--F5, no overrides: 61/61 (100.0%).


Treatment pruning text in the factsheet (L6): Platform files, all files (no overrides): 0 services, F1--F5, no overrides: 0 services, Chapter 5 example, with its overrides: 0 services, Q2.1 sweep on F1 (complete overrides): 0 services, M1.3a probes (no overrides): 0 services.

## M1.2b Provenance of States

A state's origin is artefact-derived (verifier traits), override, or default Unknown. From the factsheet alone, the origin is unique only when the state differs from what the listed verifier traits give (then it must be an override); every other state is consistent with an override that sets the same value.

| Set | States | Truth: artefact | Truth: override | Truth: default | Origin unique from the factsheet alone | of which overrides | From factsheet plus input files |
|---|---|---|---|---|---|---|---|
| Platform files, all files (no overrides) | 9000 | 256 | 0 | 8744 | 0/9000 (0.0%) | 0 | decided by the override file, the Compose file, and the verifier rule |
| F1--F5, no overrides | 405 | 24 | 0 | 381 | 0/405 (0.0%) | 0 | decided by the override file, the Compose file, and the verifier rule |
| Chapter 5 example, with its overrides | 45 | 3 | 14 | 28 | 14/45 (31.1%) | 14 | decided by the override file, the Compose file, and the verifier rule |
| Q2.1 sweep on F1 (complete overrides) | 1035 | 0 | 1035 | 0 | 576/1035 (55.7%) | 576 | decided by the override file, the Compose file, and the verifier rule |
| M1.3a probes (no overrides) | 1755 | 56 | 0 | 1699 | 0/1755 (0.0%) | 0 | decided by the override file, the Compose file, and the verifier rule |
