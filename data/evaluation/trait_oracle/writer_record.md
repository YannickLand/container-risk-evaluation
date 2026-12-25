# Record of the Trait Oracle Writing Run

## Set-up

- Date: 2026-12-13.
- Writer: sub-agent run on the model named by the author, `gpt-6.2-sol` (the agent could not report its model name or version).
- Context: fresh context; working directory `trait_oracle_workspace` outside both repositories, containing the writer instructions (`writer_readme.md`) and the package built by `tools/build_trait_oracle_package.py` (`manifest.json` lists provenance and hashes): Docker Compose reference and how-to pages from `docker/docs` at commit 79433868d4795f4a5a72c5d036f22ef3f191e856, the 66-trait vocabulary with descriptions from the ontology (CSRO commit e66340b), the key list of Card Q3.1, and the output format.
- Not in the package: tool source, tool output, card predictions, calculator, snapshot.
- Disclosure: before the run, the assistant had seen a few outputs of the tool for small Compose files (default capability traits, `external_network` for a service without network settings, absence of `external_network` for `network_mode: none`) while building inputs for the hand oracle. The writer did not see them.

## Prompt

```
Your working directory is <git>/temp\trait_oracle_workspace. Read README.md in that directory and follow it exactly; it describes the task, the allowed inputs, the deliverables, and the decision log. Read and write only inside <git>/temp\trait_oracle_workspace: do not read, list, or search any parent directory or any other path on this machine, and do not use network access (no web fetching or searching, no package installation). The only Docker command you may run is the reference command given in README.md. Run Python only with the standard library. When finished, give the final report that README.md asks for.
```

## Outcome

- One turn, about 7 minutes, no clarifying questions.
- 524 cases: 296 mapped, 52 negative, 61 unmodelled, 9 combined, 88 evasion, 18 invalid; 34 keys or features; 61 of the 63 non-Dockerfile traits are expected at least once (`host-level_firewall` and `proxy-redirect_network` never).
- Decision log with 48 entries (13 vocabulary gaps, 17 description ambiguities, 8 reference ambiguities, 10 runtime defaults not defined in the documents).
- Checks by the assistant: regeneration reproduces all fixtures and `expected_traits.json` byte for byte; the reference command was rerun for all 524 cases (506 valid, 18 invalid as intended) and `reference_status.json` is identical to the writer's; every entry has the required fields, unique identifiers, sorted traits from the vocabulary, no Dockerfile traits, and no traits for invalid cases.
- Isolation: the tool calls of the sub-agent are not visible to the assistant; the absence of reads outside the workspace rests on the writer's report.

## Second Round (author rulings)

After reading the decision log the author issued rulings (`author_rulings.md`): R1 Docker's default capability set counts (source: the Docker Engine page `engine_runtime_privilege.md`), R2 defensive network rule, R3 user names other than `root` insufficient, R4 image trait kept, R5 every absolute host path and every `..` path is a privileged host directory, R6 D25, D26, D32, D44 confirmed. The same writer (retained context) applied them in one further turn.

- Cases: 558 (310 mapped, 52 negative, 58 unmodelled, 31 combined, 89 evasion, 18 invalid), up from 524.
- Decision log: 64 entries; D1, D3, D5, D18, D30 fully superseded, D2, D21, D31, D33 partly (earlier text retained); new entries D49 to D64 cover capability combinations (documented default set, case and prefix, nonempty requests, adds after drops, `ALL` with drops, privileged mode and device access), network donors and attachments, and bind-source classification (`~`, `..` segments, named host binds).
- Checks by the assistant: regeneration is byte-identical; the reference command was rerun for all 558 cases (540 valid, 18 invalid as intended) and `reference_status.json` is identical; format checks as in the first round; spot checks show the 14 default capability traits for a service without capability settings, none after `cap_drop: ALL`, all capability traits and `device_access` with `privileged: true`, and `privileged_host_volume` for `..` and `~` sources but not for `./` sources.
- Judgement points that the rulings left open and the writer decided: capability names are normalised; explicit nonempty requests count even if redundant; named adds win ordinary overlaps; `ALL` adds honour named drops; privileged mode overrides capability lists and implies device access; network donor chains are followed, unknown donors and conflicting attachments count as external, `none` contributes no attachment, a host driver alone is not host namespace sharing; bind sources are classified as declared, `/` or `~` or whole `..` segments qualify, embedded dots do not, and named volumes qualify only with a declared host bind.
- Known mapping problem for the harness: the oracle uses the ontology identifiers `cap_drop: ALL` and generic `cap_add`/`cap_drop`, whereas the tool uses `cap_drop_all`.

## Points Reviewed in the First Version

The expected sets are closed-world, so every choice in the decision log changes what counts as missed or spurious. The choices that dominate the counts:

- D1: capabilities a container has without `cap_add` are not traits (only explicit, effective `cap_add` entries are).
- D6: a service without network settings has `external_network`; an explicitly internal default network gives `internal_network`.
- D7 and D8: no `non-root_user` without an explicit UID above zero; a user name other than `root` is not sufficient.
- D40: every active service with an image has `container_image_name` (501 of 506 valid cases).
- D21 and D18: a named volume bound to a privileged host path has both `named_volume` and `privileged_host_volume`; `/etc` qualifies, ordinary application data does not.
- D25 and D26: `privileged_port` follows the requested host binding below 1024, and for a range only if all permissible host ports are low.
- D32: macvlan and `ipvlan_mode: l2` count as `layer2_network`.
- D44: how invalid probes relate to the permissiveness of the reference command (read the entry before freezing).
