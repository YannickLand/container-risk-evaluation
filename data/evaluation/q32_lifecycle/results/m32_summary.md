# Q3.2 Results: Lifecycle Integration

## M3.2a Run Time

Machine: Intel(R) Core(TM) i5-7500 CPU @ 3.40GHz | 4 logical processors | 16 GB RAM; Docker 29.9.3 on linux/amd64; image id `sha256:eae9ca28841e31d69429e7456767106aee80e3933637e1f9a0aa0bf8fc7352c1`; Python 3.12 in the image. Warm analysis: `generate_factsheet` on the parsed Compose file after one warm-up call, 5 repeats per file, 167 files (the 162 development files and F1 to F5). Start-up and container times are wall clock times of separate processes (10 repeats; image cached locally). Development corpus and fixtures; no pass or fail threshold.

| Measure | n | Mean | Median | 95th percentile | Maximum |
|---|---|---|---|---|---|
| Warm analysis per file (s) | 167 | 0.075 | 0.050 | 0.189 | 0.293 |
| Warm analysis per service (s) | 167 | 0.031 | 0.043 | 0.050 | 0.070 |
| Python start (`python -c pass`) (s) | 10 | 0.127 | 0.122 | 0.182 | 0.182 |
| Package import (`import factsheet.factsheet_generator`) (s) | 10 | 0.348 | 0.347 | 0.364 | 0.364 |
| CLI `--help` (s) | 10 | 0.323 | 0.320 | 0.348 | 0.348 |
| CLI full run on F1 (process start included) (s) | 10 | 0.477 | 0.464 | 0.578 | 0.578 |
| CLI full run on F1 with Dockerfile and Hadolint (s) | 10 | 1.913 | 0.827 | 6.371 | 6.371 |
| Container start (`docker run`, trivial command) (s) | 10 | 0.880 | 0.839 | 1.328 | 1.328 |
| Container run of the CLI on F1 (s) | 10 | 1.536 | 1.555 | 2.009 | 2.009 |

Warm analysis time against the number of services in the file:

| Services in the file | Files | Mean time per file (s) | Mean time per service (s) |
|---|---|---|---|
| 1 | 87 | 0.046 | 0.046 |
| 2--5 | 31 | 0.059 | 0.020 |
| 6--15 | 33 | 0.102 | 0.012 |
| more than 15 | 16 | 0.206 | 0.009 |

## M3.2b Interface Inventory (Verified by Running)

Image: ["python","-m","api.api_server"] | user=10001 | exposed={"5004/tcp":{}} | workdir=/app | created=2026-11-28T14:02:33.251205954Z

```
Python 3.12.16
Haskell Dockerfile Linter 2.12.0
click                     8.5.1
Flask                     3.1.3
flask-cors                6.0.5
PyYAML                    6.0.4
```

### Command line

| Case | Exit status | stdout bytes | Last line on stderr |
|---|---|---|---|
| valid file | 0 | 0 | Factsheet written to /tmp/o.json |
| valid file with a risk that reaches Significant | 0 | 0 | Factsheet written to /tmp/o.json |
| missing input file | 2 | 0 | Error: Invalid value for 'COMPOSE_FILE': File '/nonexistent.yml' does not exist. |
| empty Compose file | 1 | 0 | AttributeError: 'NoneType' object has no attribute 'get' |
| malformed YAML | 1 | 0 |   in "/demo/malformed.yml", line 2, column 1 |
| override file missing | 2 | 0 | Error: Invalid value for '--overrides': File '/nonexistent.json' does not exist. |
| unwritable output path | 1 | 0 | Error: [Errno 2] No such file or directory: '/proc/nonexistent/o.json' |
| extract-traits | 0 | 2308 |  |

### REST interface (the image's default command; port 5004)

| Request | HTTP status and content type | Response bytes |
|---|---|---|
| GET /api/v1/health | 200 application/json | 20 |
| GET /api/v1/version | 200 application/json | 88 |
| GET /api/docs (Swagger UI) | 200 text/html; charset=utf-8 | 0 |
| POST generate-factsheet | 200 application/json | 501440 |
| POST generate-factsheet, inline JSON overrides | 200 application/json | 460615 |
| POST generate-factsheet, Dockerfile | 200 application/json | 502391 |
| POST extract-traits | 200 application/json | 2307 |
| POST generate-treatment-report | 200 application/json | 73927 |
| POST generate-factsheet, no file | 400 application/json | 63 |
| POST generate-factsheet, malformed YAML | 400 application/json | 144 |
| POST generate-factsheet, risk at Significant | 200 application/json | 260845 |

The factsheet returned by the REST interface equals the factsheet written by the command line for F1: True. Server header: Server: Werkzeug/3.1.9 Python/3.12.16.

### Offline operation

| Case | Exit status | Output |
|---|---|---|
| cli with network none | 0 | stdout bytes 0 |
| REST health inside a container with network none | 0 | {
  "status": "ok"
} |

## M3.2d Lifecycle Coverage (Design Analysis)

Placements mentioned in the records are marked with the record identifiers (E1 to E6; pointers from the card, no statement content).

| Lifecycle point | Status | Basis | Mentioned in |
|---|---|---|---|
| Editing (developer's machine) | possible with existing interfaces | command line or container on a local file; no editor integration | |
| Pre-commit | possible with existing interfaces | a hook can call the container or the command line; offline; about 2 s per file including container start (M3.2a); not demonstrated | E1 (hook on the device) |
| Pipeline (pull request) | demonstrated (local dry run and hosted run on a public repository) | workflow, wrapper, and four pull request scenarios in `demo/` (M3.2c) | E2, E3, E4, E6 |
| Release or deployment decision | possible with existing interfaces | the wrapper can gate a release branch or an environment; the policy for pre-existing findings and the threshold are configuration of the wrapper, not of the tool | E4 (risk-based release policy) |
| Central on-demand service | possible with existing interfaces | the REST interface in the published image (port 5004, upload of the Compose file); development server only | E1 |
| Runtime monitoring | not provided | the tool analyses descriptors, not running containers | |
| Comparison of Compose version histories | not provided | each run analyses one revision; the replay of changes is in Card Q3.3 | E3 |
| Update of the knowledge base | not provided as a function | a new image or a replaced data directory (`--data-dir`) is needed; stored factsheets are not flagged (Card Q3.3) | E1 |
