# Index of Questions, Metrics, Scripts, and Result Files

The evaluation has three goals with three questions each. A question is answered with several metrics; every metric has an identifier (M followed by the question number and a letter) that appears in script and result file names.
All paths are relative to `data/evaluation/`.

**Sets of inputs.** *Fixtures* are Compose files and variants that we constructed. The *public corpus* has a *development set* (used to build and pilot the fixtures, relations, and classification rules; files and results are marked `development` or `pilot`) and a *held-out set* (the reported corpus measurements; marked `held-out`). The *platform files* are a set of Compose files that cannot be published; their results are aggregate tables in `corpus/results/platform_*.md`.

## Goal G1: Consistent Reproducibility

| Question | Metric | What is computed | Scripts | Results |
|---|---|---|---|---|
| Q1.1 Output stability | M1.1a repeat stability | Number of distinct outputs over five runs with different hash seeds, for fixtures and corpus files | `q11_relations/harness.py`, `corpus/pilot.py` | `q11_relations/results/m11_summary.md`; `corpus/results/pilot_*_summary.md`, `platform_m31a_m11a_summary.md` |
| | M1.1b equivalence stability | Identical risk content for Compose files that the Compose reference defines as equivalent (single relations and seeded compositions) | `q11_relations/build.py`, `harness.py` | `q11_relations/results/m11_summary.md`, `RELATIONS.md`, `reference_gate.json` |
| | M1.1c sensitivity | Change of the predicted output components when one modelled setting changes (15 pairs) | `q11_relations/harness.py` | `q11_relations/results/m11_summary.md` |
| | M1.1d input dependencies | Probes of Dockerfile mapping, override handling, ordering, and execution environment | `q11_relations/m11d.py`, `m11d_container.py` | `q11_relations/results/m11d_summary.md` |
| Q1.2 Traceable rationale | M1.2a link completeness | Whether each link from artefact to trait, state, scenario, rating, and treatment is resolvable from the factsheet | `q12_trace/m12.py` | `q12_trace/results/m12ab_*summary.md`, `corpus/results/platform_m12ab_summary.md` |
| | M1.2b provenance of states | Whether the origin of an assumption state (artefact, override, default) can be determined from the factsheet | `q12_trace/m12.py` | same as M1.2a |
| | M1.2c reconstruction agreement | Agreement of the tool, the independent calculator, and the hand oracle per element | `calculator/`, `oracle/`, `q12_trace/m12c.py`, `tools/oracle_*.py` | `oracle/results_summary.md`, `q12_trace/results/m12c_*summary.md`, `corpus/results/platform_m12c_summary.md` |
| | M1.2d conflict probe | Which state wins when an override contradicts the artefact evidence | `q12_trace/m12.py` | `q12_trace/results/m12d_summary.md` |
| Q1.3 Manual input in the derivation | M1.3a detector applicability | For each of the 45 assumptions, whether a detector exists and works (probes) | `q13_derivation/probes.py` | `q13_derivation/results/m13a_summary.md` |
| | M1.3b Unknown rates | Share and number of Unknown states per service | `q13_derivation/m13b.py` | `q13_derivation/results/m13b_*summary.md`, `corpus/results/platform_m13b_summary.md` |
| | M1.3c evidence per assumption | Evidence classes that could derive each assumption and their typical holders | `q13_derivation/m13c.py` | `q13_derivation/results/m13c_evidence_classes.md` |
| | M1.3d step inventory | Steps of the derivation executed by the tool and steps that remain manual | (descriptive) | `q13_derivation/results/m13d_step_inventory.md` |

## Goal G2: Context-Aware Risk Interpretation

| Question | Metric | What is computed | Scripts | Results |
|---|---|---|---|---|
| Q2.1 Context-dependent ratings | M2.1a variation and rule properties | Rating signatures of the 22 scenarios and structural properties of the rules | `q21_context/m21a.py` | `q21_context/results/m21a_summary.md` |
| | M2.1b paired-context test | Change of ratings between pairs of postures over the lattice of 19,683 category-level postures and noisy scenario variants | `q21_context/lattice.py`, `noisy.py`, `tool_runs.py` | `q21_context/results/m21b_*_summary.md`, `tool_sample_summary.md` |
| | M2.1c scenario sweep | Whether each scenario profile selects itself and what the attack-action set depends on | `q21_context/tool_runs.py` | `q21_context/results/tool_sample_summary.md` |
| | M2.1d scenario approximation | Rating from the deployment's own states against the rating reported from the matched scenario | `q21_context/lattice.py`, `noisy.py`, `tool_runs.py` | same as M2.1b |
| | M2.1e context effect at scale | Risk levels of corpus services under each of the 22 profiles | `q21_context/corpus_sweep.py` | `q21_context/results/m21e_*_summary.md`, `corpus/results/platform_m21e_summary.md` |
| Q2.2 Treatment chain | M2.2a chain completeness | Share of actions and treatments with the complete chain from artefact to treatment, and guidance links | `q22_chain/m22.py` | `q22_chain/results/m22_tool*_summary.md`, `m22_guidance_summary.md`, `corpus/results/platform_m22_summary.md` |
| | M2.2b filtering rule check | Whether the listed treatments equal the expected set per risk | `q22_chain/m22.py` | `q22_chain/results/m22_tool_summary.md` |
| | M2.2c proportionality | Number and order of listed treatments | `q22_chain/m22.py` | `q22_chain/results/m22_tool*_summary.md`, `m22_lattice_summary.md` |
| Q2.3 Adaptable representation | M2.3a representation inventory | Representations available from the tool | `q23_representation/m23.py` | `q23_representation/results/m23_summary.md` |
| | M2.3b role-by-information matrix | Information elements by stakeholder role (design analysis) | `q23_representation/m23.py` | same |
| | M2.3c needs coverage | Needs from the interviews and whether a transformation of the factsheet meets them | `q23_representation/m23.py` | same |

## Goal G3: Continuous Technical Integration

| Question | Metric | What is computed | Scripts | Results |
|---|---|---|---|---|
| Q3.1 Artefact coverage | M3.1a analysis outcome | Outcome per file and service, semantic-changing Compose features, warnings | `corpus/pilot.py`, `m31a_warnings.py` | `corpus/results/pilot_*_summary.md`, `m31a_warnings_*.md`, `platform_m31a_*.md` |
| | M3.1b key coverage | Per-key extraction against expected traits (fixtures) and by occurrence in corpus files | `trait_oracle/`, `tools/trait_oracle_score.py`, `corpus/key_coverage.py`, `variant_coverage.py` | `trait_oracle/results/m31b_*`, `corpus/results/key_coverage_*.md`, `variant_coverage_*.md`, `platform_m31b_*.md` |
| | M3.1c Dockerfile path | Share of services with `build:`, and which Dockerfile-derived traits the knowledge base uses | `corpus/key_coverage.py`, `m31c_kb_use.py` | `corpus/results/key_coverage_*.md`, `m31c_kb_use.md` |
| | M3.1d requested artefact types | Artefact types raised in the interviews and whether the tool supports them | (descriptive) | `corpus/results/m31d_requested_artefacts.md` |
| | M3.1e evasion variants | Detection of critical settings expressed through anchors, extensions, interpolation, `extends`, `include`, and profiles | `tools/trait_oracle_evasion.py` | `trait_oracle/results/m31e_evasion.md` |
| Q3.2 Lifecycle integration | M3.2a run time | Warm analysis time, start-up time, and time against file size | `q32_lifecycle/m32.py`, `timing_container.py` | `q32_lifecycle/results/m32_summary.md`, `m32a_held-out_summary.md`, `corpus/results/platform_m32a_summary.md` |
| | M3.2b interface inventory | Command line, REST interface, container image, offline operation (verified by running) | `q32_lifecycle/m32.py` | `q32_lifecycle/results/m32_summary.md` |
| | M3.2c pipeline demonstration | Pull request scenarios in a hosted workflow with a gate wrapper | `q32_lifecycle/demo/` | `q32_lifecycle/results/m32c_hosted_summary.md`, `hosted_*.json` |
| | M3.2d lifecycle coverage | Lifecycle points that the interfaces support (design analysis) | (descriptive) | `q32_lifecycle/results/m32_summary.md` |
| Q3.3 Change responsiveness | M3.3a trait-gate sweep | Expected attack-action sets for all combinations of the required traits of each technique | `q33_change/m33.py` | `q33_change/results/m33a_summary.md` |
| | M3.3b change replay | Replay of commit pairs of public repositories, classified before the run | `q33_change/sample.py`, `classify.py`, `expected.py`, `run_replay.py` | `q33_change/results/m33b_*_summary.md`, `classification_*.json` |
| | M3.3c change propagation | Which output components change when one setting or one assumption state changes | `q33_change/m33.py` | `q33_change/results/m33c_summary.md` |
| | M3.3d knowledge change | Effect of edits of the knowledge base on the output (copy of the exports and end to end through an RDF engine) | `q33_change/m33d.py`, `stage_b.py`, `stage_b_score.py` | `q33_change/results/m33d_*` |

## Other Contents

- `calculator/` and `calculator_spec/`: the independent calculator, its decision log (`calculator/SPEC_DECISIONS.md`), the specification package, and the record of the writer session.
- `oracle/`: the hand oracle (ten attack actions) and its comparison with the calculator and the tool.
- `trait_oracle/oracle/`: the 558 fixtures with expected traits (`expected_traits.json`), the generator, the decision log, and the amendments; `trait_oracle/` holds the rulings, the trait mapping, and the Compose reference pages.
- `q11_relations/fixtures/`: the six base fixtures, their variants, and the manifest of all files with hashes.
- `corpus/selection_record.json`: repositories, revisions, licences, and file hashes of the public corpus; `fetch.py` downloads the files.
- Further result files (`*_results.json`) hold the data behind each summary.
