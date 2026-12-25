# M1.3d: Step Inventory of the Derivation (Descriptive)

Pipeline steps of the evaluated tool (commit `c4936bd`) and the manual steps around it. Descriptive list; no automation ratio (Card Q1.3). Basis per entry: reading of the tool's generator (`factsheet_generator.generate_factsheet`, steps 1--4e) and command line, and the results of M1.1d, M1.3a, and M3.1e. Roles use the stakeholder names of the thesis; "multiple" and "unknown owner" are allowed.

## Steps Executed by the Tool

| # | Step | What it does | Manual input it needs | Basis |
|---|---|---|---|---|
| 1 | Parse | Reads one Compose file with a YAML parser and an optional override file (`.json`, `.yaml`, or `.conf`) | The Compose file must be a single, already composed file; `extends`, `include`, `profiles`, and interpolation are not resolved (M3.1e) | `cli.generate_factsheet`, `_load_overrides`; M1.1d D3 |
| 2 | Normalise | Brings short and long syntax of the modelled Compose keys into one form | none | `compose_normalizer.normalize_compose`; step 1 of the generator |
| 3 | Extract traits | Derives deployment traits per service from the normalised keys | none (what is mapped is limited, see M3.1b) | `trait_extractor.extract_all_traits`; step 3 |
| 4 | Run Hadolint | Optional: analyses Dockerfiles given on the command line and adds Dockerfile traits | The Dockerfiles, supplied explicitly and mapped to services by position (see manual step 1); Hadolint must be installed | `dockerfile_analyzer.analyze_dockerfile`; step 3b; M1.1d D1, D2; M1.3a |
| 5 | Evaluate states | Sets each of the 45 assumption states to Satisfied, Dissatisfied, or Unknown from presence and absence verifiers over the traits; overrides take precedence | Overrides for every state without a detector (40 of 45) | `assumption_evaluator.evaluate_all_assumptions`; step 4a; M1.3a, M1.3b |
| 6 | Apply overrides | Replaces states by user-supplied values (full identifier, short identifier, or category) | The override file itself (manual step 2) | `assumption_evaluator`; `_load_overrides`; M1.1d D3 |
| 7 | Match scenario | Scores the 22 context scenarios against the evaluated states and picks the best fit; ties are decided by exact matches and then by snapshot order | none; the tie is not indicated | `scenario_matcher.find_best_scenario`; step 4b; M1.1d D4 |
| 8 | Select actions | Lists the attack techniques whose required traits are all present, with the matched scenario's context | none | `find_matching_attack_actions`; step 4d |
| 9 | Attach ratings | Attaches exploitability, exposure, likelihood, impact, and risk levels of the matched scenario, taken from the knowledge snapshot (precomputed there by the calculation query, not computed at run time) | none | `_build_attack_action_output`, `_build_impact`, `_build_risk`; hand oracle (M1.2c) |
| 10 | Filter treatments | Removes treatments that address an assumption already Satisfied and annotates the rest with their assumption state and weight | none | `_prune_satisfied_treatments`, `_annotate_treatments`; step 4e |
| 11 | Emit | Writes the factsheet as JSON, one entry per service; an optional second command extracts a treatment report | none | `cli.generate_factsheet`, `treatment_report` |

## Manual Steps Around the Tool

| # | Step | Who typically does it | Basis |
|---|---|---|---|
| 1 | Supply the Dockerfile mapping (order of Dockerfiles equals order of services; a surplus Dockerfile is ignored silently) | Container Developers | M1.1d D1 |
| 2 | Supply assumption states for the 40 assumptions without a detector, as individual or category entries, with truthful evidence (classes in M1.3c) | multiple (System Operators, Security Experts, Container Developers) | M1.3a, M1.3c |
| 3 | Prepare a single resolved Compose file (resolve `extends`, `include`, `profiles`, interpolation, multi-file composition) | Container Developers | M3.1e; added from the findings, not in the card list |
| 4 | Interpret the factsheet: relate the matched scenario's ratings to the deployment, check ties and ignored override entries, which the factsheet does not report | Security Experts | M1.1d D3, D4; Card Q1.2 (ratings belong to the matched scenario) |
| 5 | Accept or reject residual risk | unknown owner (operator or business decision; not supported by the tool) | Card Q1.3 list |
| 6 | Choose and schedule treatments from the filtered list | multiple (System Operators, Container Developers) | Card Q1.3 list; step 10 |
| 7 | Maintain the knowledge base: ontology, scenario profiles, rule weights, and the export of the knowledge snapshot | Security Experts | Chapter 5 method; step 9 (ratings precomputed in the snapshot) |

Counts: 11 steps executed by the tool (the evaluation of states and the application of overrides are two steps of one function call), 7 manual steps, of which 6 are named in the card and one (step 3) was added from the M3.1e findings.
