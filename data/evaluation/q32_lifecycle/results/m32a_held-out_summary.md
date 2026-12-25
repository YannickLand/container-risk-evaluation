# Q3.2 Results: Lifecycle Integration

## M3.2a Run Time

Machine: Intel(R) Core(TM) i5-7500 CPU @ 3.40GHz | 4 logical processors | 16 GB RAM; Docker 29.9.3 on linux/amd64; image id `sha256:eae9ca28841e31d69429e7456767106aee80e3933637e1f9a0aa0bf8fc7352c1`; Python 3.12 in the image. Warm analysis: `generate_factsheet` on the parsed Compose file after one warm-up call, 5 repeats per file, 88 files (the 162 development files and F1 to F5). Start-up and container times are wall clock times of separate processes (10 repeats; image cached locally). Development corpus and fixtures; no pass or fail threshold.

| Measure | n | Mean | Median | 95th percentile | Maximum |
|---|---|---|---|---|---|
| Warm analysis per file (s) | 88 | 0.073 | 0.058 | 0.128 | 0.411 |
| Warm analysis per service (s) | 88 | 0.027 | 0.019 | 0.051 | 0.092 |
| Python start (`python -c pass`) (s) | 10 | 0.123 | 0.121 | 0.136 | 0.136 |
| Package import (`import factsheet.factsheet_generator`) (s) | 10 | 0.338 | 0.338 | 0.354 | 0.354 |
| CLI `--help` (s) | 10 | 0.313 | 0.310 | 0.331 | 0.331 |
| CLI full run on F1 (process start included) (s) | 10 | 0.472 | 0.462 | 0.584 | 0.584 |
| CLI full run on F1 with Dockerfile and Hadolint (s) | 10 | 0.582 | 0.582 | 0.604 | 0.604 |
| Container start (`docker run`, trivial command) (s) | 10 | 0.669 | 0.663 | 0.711 | 0.711 |
| Container run of the CLI on F1 (s) | 10 | 1.088 | 1.047 | 1.329 | 1.329 |

Warm analysis time against the number of services in the file:

| Services in the file | Files | Mean time per file (s) | Mean time per service (s) |
|---|---|---|---|
| 1 | 29 | 0.049 | 0.049 |
| 2--5 | 39 | 0.061 | 0.020 |
| 6--15 | 16 | 0.093 | 0.011 |
| more than 15 | 4 | 0.281 | 0.007 |

Files not timed because the warm path (PyYAML parse and `generate_factsheet`) failed: 3.
