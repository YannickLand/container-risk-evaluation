# Q1.3 Probes (M1.3a)

Probes for the detector applicability of the assumptions (question Q1.3).

```powershell
python probes.py write
python probes.py run   --out <dir>
python probes.py score --out <dir> --risk-export <risk_export.jsonld of the evaluated tool>
```

`run` needs Docker and the evaluated image `thesis-factsheet-example:c4936bd`; it runs 39 one-service probes (`inputs/`), the Hadolint failure probes with the stand-in executables in `shims/`, and the 558 fixtures of the trait oracle (`../trait_oracle/oracle/fixtures`) without overrides.
Expected states are fixed in `probes.py` before the run.
Results: `results/m13a_summary.md` and `results/m13a_results.json`.
