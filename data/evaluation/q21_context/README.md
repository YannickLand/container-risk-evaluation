# Q2.1 Analyses (Context-Dependent Ratings)

Run order and commands (snapshot directory defaults to the calculator workspace of the specification package; pass `--snapshot-dir` otherwise):

```powershell
python m21a.py                                   # M2.1a, calculator only
python lattice.py                                # M2.1b and M2.1d on the 19,683-posture lattice, about 20 minutes on four cores
python noisy.py                                  # noisy scenario variants, 20 draws, about 8 minutes
python manifest.py                               # writes manifest.json (seeded tool sample)
python tool_runs.py prepare --out <dir>          # then: run, score (evaluated image, Docker required)
python corpus_sweep.py run --files <corpus dir> --out <dir>   # then: retry, score (M2.1e pilot)
python summarise.py                              # summaries of the calculator parts
```

All calculations use the independent calculator in `../calculator` unchanged. Seeds use the prefix `q21-v1`.
Results are in `results/`; `INDEX.md` at the repository root lists them per metric.
