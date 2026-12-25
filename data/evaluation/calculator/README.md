# Stand-alone risk calculator

Use Python 3.10 or later. No dependencies or network access are required. From the
workspace root, run:

```powershell
python -B -m calculator all --risk-export .\package\snapshot\risk_export.jsonld --rule-export .\package\snapshot\rule_export.jsonld --input .\calculator\input.json --output .\calculator\output.json
```

Create `input.json` using the input format in `package/interface.md`. For example:

```json
{"service_id": "example", "traits": [], "overrides": {"IMG": "Satisfied"}}
```

Replace `all` with `states`, `scenario`, `ratings`, `actions` or `treatments`
to run individual stages, using that command's input format. Use `link_check`
without `--input` to compare stored and derived treatment links. Use absolute
paths if launching from another directory where `calculator` is importable.
Invalid input is reported on standard error with exit status 2.

In Python, `calculator.load_snapshot(risk_path, rule_path)` loads both exports.
Each command is also a function accepting `(input_object, snapshot)`. Call
`calculator.link_check(None, snapshot)` for the input-free check.

Run the standard-library tests from the workspace root:

```powershell
python -B -m unittest discover -s .\calculator\tests -v
```

See `SPEC_DECISIONS.md` for interpretations and observed discrepancies.
