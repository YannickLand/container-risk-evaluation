# Platform Files: Run Time (M3.2a)

Aggregate figures for the platform files (confidential; no file, service, or image names). The evaluated image is `thesis-factsheet-example:c4936bd`; the scripts are those of the held-out run with the platform files in place of the public corpus. Every file counts as a headline file; rows that repeat the same files are marked.


## M3.2a Run Time

Machine: Intel(R) Core(TM) i5-7500 CPU @ 3.40GHz | 4 logical processors | 16 GB RAM; Docker 29.9.3 on linux/amd64; image id `sha256:eae9ca28841e31d69429e7456767106aee80e3933637e1f9a0aa0bf8fc7352c1`; Python 3.12 in the image. Warm analysis: `generate_factsheet` on the parsed Compose file after one warm-up call, 5 repeats per file, 88 files (the 162 development files and F1 to F5). Start-up and container times are wall clock times of separate processes (10 repeats; image cached locally). Development corpus and fixtures; no pass or fail threshold.

| Measure | n | Mean | Median | 95th percentile | Maximum |
|---|---|---|---|---|---|
| Warm analysis per file (s) | 88 | 0.058 | 0.052 | 0.092 | 0.100 |
| Warm analysis per service (s) | 88 | 0.036 | 0.045 | 0.054 | 0.084 |
| Python start (`python -c pass`) (s) | 10 | 0.131 | 0.131 | 0.140 | 0.140 |
| Package import (`import factsheet.factsheet_generator`) (s) | 10 | 0.397 | 0.361 | 0.545 | 0.545 |
| CLI `--help` (s) | 10 | 0.333 | 0.325 | 0.394 | 0.394 |
| CLI full run on F1 (process start included) (s) | 10 | 0.489 | 0.479 | 0.589 | 0.589 |
| CLI full run on F1 with Dockerfile and Hadolint (s) | 10 | 0.619 | 0.610 | 0.698 | 0.698 |
| Container start (`docker run`, trivial command) (s) | 10 | 0.699 | 0.698 | 0.726 | 0.726 |
| Container run of the CLI on F1 (s) | 10 | 1.106 | 1.077 | 1.325 | 1.325 |

Warm analysis time against the number of services in the file:

| Services in the file | Files | Mean time per file (s) | Mean time per service (s) |
|---|---|---|---|
| 1 | 47 | 0.049 | 0.049 |
| 2--5 | 32 | 0.063 | 0.024 |
| 6--15 | 9 | 0.091 | 0.012 |
