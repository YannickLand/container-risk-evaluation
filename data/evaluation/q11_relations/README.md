# Q1.1 Stability Fixtures and Equivalence Relations

Generator and reference gate for the equivalence relations of question Q1.1 (output stability).

```
python build.py generate    # fixtures/ and manifest.json, deterministic (seed q11-v1)
python build.py gate        # runs `docker compose config` on every file (Docker required) -> reference_gate.json
python build.py report      # RELATIONS.md: relations, gate results, compositions, sensitivity pairs
```

- `lib.py`: Compose model, YAML emitter (layout options), and the relations as pure transformations.
- `build.py`: base fixtures F1--F5, single-relation and seeded composed variants, sensitivity pairs, gate, report.
- `fixtures/<base>/base.yaml`, `single/`, `composed/`: generated files; F1 also carries its Dockerfile and override file. Single-relation files are deduplicated: up to three seeds are tried per relation and only files that differ from the base and from each other are kept (deterministic relations such as A4 and A5 give one file per base).
- `RELATIONS.md`: relation list, gate results, composition summary, and sensitivity pairs.
- `harness.py`, `container_runner.py`: M1.1a--c on the evaluated container image (results in `results/m11_*`).
- `m11d.py`, `m11d_container.py`, `m11d/inputs/`: M1.1d probes of input dependencies (results in `results/m11d_*`); `python m11d.py run --risk-export F --run-dir DIR`, then `score`.
- Sensitivity pairs (class C) reuse frozen fixtures of the trait oracle; the predicted change is the difference of the oracle's expected traits.
- Every file of a base fixture is checked with the project directory set to the base fixture's folder, so relative sources resolve identically.
