# Container Risk Evaluation Artefacts

Data and software artefacts of an evaluation of a factsheet tool and its semantic security risk knowledge base, which identify security risks and treatment options for container deployments (Docker Compose files and Dockerfiles) in Operational Technology (OT) contexts.
The artefacts accompany the doctoral thesis of Yannick Landeck, which describes the approach, the instantiation, and the evaluation. The thesis defines the questions, metrics, and expected results; `INDEX.md` lists, for every metric, what is computed, which script computes it, and where the result is.

## Contents

| Part | Description |
|---|---|
| `data/evaluation/calculator/`, `calculator_spec/` | Independent calculator of the rating, scenario-matching, and treatment-filtering rules, written by a language model from the specification only; the specification package, the exported snapshot, the decision log, and the record of the writer session |
| `data/evaluation/oracle/` | Hand oracle of ten attack actions and its comparison with the calculator and the tool |
| `data/evaluation/trait_oracle/` | 558 Compose fixtures with expected traits, generator, decision log, rulings, trait mapping, scoring results, and copies of the Compose reference pages that the expectations rest on |
| `data/evaluation/q11_relations/` | Six base fixtures, equivalence-preserving and sensitivity variants (1,318 files), the reference gate, the harness, and results |
| `data/evaluation/q12_trace/`, `q13_derivation/`, `q21_context/`, `q22_chain/`, `q23_representation/`, `q32_lifecycle/`, `q33_change/` | Scripts, inputs, and results per evaluation question |
| `data/evaluation/corpus/` | Selection record and search scripts of the public corpus (development and held-out sets), fetch script, run scripts, and results; results on the platform files are aggregate tables (`results/platform_*.md`) |
| `data/phase_iii_example/` | The running example (Compose file, Dockerfile, assumption overrides) |
| `tools/` | Builders and scorers of the oracles |
| `INDEX.md` | Questions, metrics, scripts, and result files |
| `LICENSE`, `LICENSES/`, `NOTICE.md`, `MANIFEST.sha256` | Licence, third-party licences and attributions, and the SHA-256 hash of every file |

The scripts expect this directory layout (paths are relative to the repository root).

## Not Included

- Confidential material: interview records and their coding, and the platform files and their names.
- Copies of the files of the public corpus. The selection record lists repositories, revisions, licences, and blob hashes, and `data/evaluation/corpus/fetch.py` downloads the files at the recorded revisions and verifies the hashes.
- Raw outputs of the runs (large). The result files keep hashes, counts, and deviations; the scripts regenerate the raw outputs.
- The tool and the ontology repository. The evaluated tool is the factsheet generator at revision `c4936bd`, run as the container image `thesis-factsheet-example:c4936bd` (Python 3.12, Hadolint 2.12.0); the exports of the ontology that the calculator uses are in the specification package.

## Reproducing

Requirements: Python 3.12 or later (`pyyaml`, `openpyxl`, `rdflib` for some scripts), Docker, and the tool image.
Scripts that need the tool repository, the ontology repository, or a working directory read the environment variables `TOOL_REPO` (default `../container-risk-factsheet`), `CSRO_REPO` (default `../CSRO`, only for the knowledge-change experiment), and `WORK_DIR` (default `../temp`, for raw outputs).
The calculator tests run from `data/evaluation` with `python -B -m unittest discover -s calculator/tests`.
The trait oracle and the stability fixtures regenerate byte-identically with `python generate.py` in `data/evaluation/trait_oracle/oracle/` and `python build.py generate` in `data/evaluation/q11_relations/`.
Differences between this copy and the scripts as they were run: local absolute paths were replaced by the environment variables above or by placeholders, and one exclusion reason of the corpus search record was reworded.

## Scope and Limits

The artefacts document an evaluation of one instantiation in one setting. They do not show that the approach is correct, complete, or better than other approaches.
Defects of the tool that the evaluation found are reported against the evaluated version and were not fixed.
Result files marked `development` or `pilot` come from the set that was used to build the fixtures and rules; the held-out and platform results are the reported measurements.

## Licence and Citation

The material authored here is released under the MIT licence (`LICENSE`).
The Compose reference pages in `data/evaluation/trait_oracle/reference_docs/` are copies of documentation of Docker, Inc. under the Apache License 2.0, and `data/evaluation/q11_relations/sources/` contains one public Compose file under the Apache License 2.0; see `NOTICE.md` and `LICENSES/`.
See `CITATION.cff`; cite the archived release (version 0.1.0, DOI [10.5281/zenodo.25625685](https://doi.org/10.5281/zenodo.25625685)) together with the thesis.
