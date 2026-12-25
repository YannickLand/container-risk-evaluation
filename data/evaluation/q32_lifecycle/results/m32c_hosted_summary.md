# M3.2c Results: Hosted Pipeline Demonstration (GitHub Actions)

Date 2026-12-24. A public demonstration repository holds the deployment file, the gate wrapper (`gate/risk_gate.py`, `gate/run_gate.sh`), and two workflows: the gate (`risk-gate.yml`, 42 lines, 9 steps, runs on pull requests that change a Compose file) and an image cache workflow (`image-cache.yml`, 27 lines) that builds the tool image once from a pinned tool commit (`c4936bd`) and saves it in the Actions cache. The image is built in the workflow from the tool repository (not pulled from a registry; no image is published). Runner: GitHub-hosted `ubuntu-latest`. The gate threshold is `Significant`. Files of the demonstration are in `demo/` (the repository is a copy of them with the branches below).

Change scenarios (one pull request each; scenario S3 targets a base branch that already contains `pid: host`):

| Scenario | Change | Base | Expected verdict | Verdicts (5 attempts) |
|---|---|---|---|---|
| S1 | image tag `alpine:3.20` to `alpine:3.21` | baseline without `pid: host` | pass (no relevant change) | pass 5/5 |
| S2 | introduces `pid: host` | baseline without `pid: host` | fail (new finding `ContainerPtraceInjection`, risk level Significant) | fail 5/5 |
| S3 | removes `pid: host` | baseline with `pid: host` | pass | pass 5/5 |
| S4 | invalid YAML (`services: [`) | baseline without `pid: host` | fail closed (error, factsheet missing) | fail 5/5 |

Each scenario was run five times (the first run and four re-runs of the same pull request). The verdicts follow the changes in all 20 runs. In S4 the tool exits with a non-zero status without writing a factsheet and the wrapper reports an error (status 2). In S2 the gate message names the service and technique.

## Job Duration

Job duration is the time from the start of the job to its end, without the 6 to 8 s that the job waited for a runner. All runs after the image-cache workflow used the cached image.

| Condition | Runs | Mean job duration (s) | Minimum | Maximum | Image step (s) |
|---|---|---|---|---|---|
| Cached image, all scenarios | 20 | 14.0 | 10 | 18 | load 3.0 on average (2 to 5) |
| Cached image, S1 | 5 | 14.2 | 10 | 18 | |
| Cached image, S2 | 5 | 13.4 | 11 | 15 | |
| Cached image, S3 | 5 | 14.2 | 10 | 16 | |
| Cached image, S4 | 5 | 14.2 | 13 | 16 | |
| Without cache (image built in the job), S1 | 3 | 32.7 | 31 | 35 | build 25.7 on average (24 to 27) |
| Image cache workflow, cold build and save | 1 | 41 | | | build 32 |

The step that analyses the changed files at both revisions and applies the gate took 4.1 s on average with the cached image (1 to 7 s) and 1 to 2 s in the uncached runs; the variation of a few seconds between runs shows the timing variability of hosted runners. The tool time is a small part of the job; the checkout of the two repositories, the image load or build, and the container start dominate.

## What the Wrapper Adds

The tool exits with status 0 for every valid input, whatever the risk (Card Q3.2, prediction 2, confirmed by the interface inventory). The gate exists only in the wrapper:
- selection of the changed Compose files of the pull request;
- analysis of each file at the base and the head revision;
- evaluation of the risk levels against the threshold (`FAIL_AT`), with equality failing;
- comparison with the base revision (pre-existing findings do not fail);
- a fail-closed policy for a missing, empty, or unparsable factsheet.

Size of the integration: workflow 42 lines and 9 steps (of which 2 checkouts, 3 for the image, 1 for the gate), image cache workflow 27 lines, run script 28 lines, wrapper 72 lines. Effort is described, not rated; acceptability is not claimed.

## Limits

One demonstration repository, one deployment file, one change type per scenario: feasibility, not general applicability. Timings are from hosted runners at one time of day and are not generalised. The image was built in the workflow; a published image pulled from a registry was not measured, so prediction 3 of Card Q3.2 (pulling the image dominates a first run) cannot be confirmed in this form: building took 26 s of a 33 s job, and loading the cached image 3 s of a 14 s job. Platforms other than GitHub Actions were not tested. The wrapper and the repository were prepared by the author's working session. Raw per-run data: `hosted_cached.json`, `hosted_nocache.json`.
