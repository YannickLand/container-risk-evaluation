# Task: Independent Implementation of a Risk Calculation

You are asked to write a stand-alone program from a written specification.
The specification describes how a set of security-risk ratings is derived from deployment evidence and a published knowledge snapshot.
Your implementation will later be compared element by element with a reference implementation that you cannot see.
Its purpose is to test whether the written specification is sufficient to reproduce the results, so faithfulness to the text matters more than cleverness.

## What You May Use

Use only the files in the `package` directory next to this file.
Do not read any other file on this machine, do not search for other implementations of this or similar calculations, and do not use network access of any kind (no web fetching or searching, no package downloads).
If you notice that you have seen or can recall an implementation of this specific calculation, record that in `SPEC_DECISIONS.md` and continue from the text.

| Path | Content |
|---|---|
| `package/specification/chapter5_extract.tex` | Prose and tables of the specification (LaTeX source). Figures, comments, and one source-code listing have been removed on purpose; references to them are dangling. |
| `package/specification/appendix_extract.tex` | Appendix tables that belong to the specification (assumptions, impacts and scenarios, a worked example, the ontology schema inventory). |
| `package/interface.md` | Required program interface: stages, input and output formats. |
| `package/snapshot_schema.md` | Structure of the two data files (not their meaning). |
| `package/snapshot/risk_export.jsonld`, `package/snapshot/rule_export.jsonld` | The knowledge snapshot your program reads at run time. |
| `package/ontology/csro.ttl` | The published ontology (schema and instances) for reference. Your program does not need to read it. |

The specification text is the authority for the calculation procedure.
The snapshot is the authority for data values (weights, profiles, relations, rule matrices).
If they disagree, implement the procedure from the text and the data from the snapshot, and log the disagreement.

## Deliverables

Create everything in the `calculator` directory next to `package` (create it).

1. A Python package `calculator` (Python 3.10 or later, standard library only) that implements the interface in `package/interface.md`, including a command-line entry point.
2. `calculator/tests/`: unit tests that you derive from the specification text (for example the rule matrices, boundaries of the rating bands, the scenario-fit table, tie-breaking, and the worked example). Tests must not use outputs of any other implementation.
3. `SPEC_DECISIONS.md` in the `calculator` directory: the log described below.
4. `README.md` in the `calculator` directory: how to run the program and the tests, in at most one page.

## Implementation Rules

- Read weights, profiles, relations, and rule matrices from the snapshot files at run time, using the paths given on the command line. Do not copy snapshot data into source code. Constants that the specification states only in its text (for example the scenario-fit points, the satisfaction scores, and the band thresholds) may be coded as constants.
- Use exact arithmetic (`fractions.Fraction`) for all scores and comparisons; never compare floating-point values.
- The program must be deterministic and must not depend on the working directory, the clock, or the environment.
- Do not add behaviour that the specification does not describe, and do not change described behaviour because you consider it unreasonable. If you think something is wrong, implement what is written and log your remark.
- Do not tune the implementation to the worked example. Implement the rules first, then run the example as a check.

## The Decision Log

`SPEC_DECISIONS.md` is part of the result.
Add one entry every time the specification does not fully determine what your program must do, every time you had to choose between two readings, and every time the text, the tables, the appendix, the snapshot, or the interface contradict each other.
Use this format for each entry:

```
### D<number>: <short title>
- Location: <file and section or table where the issue arises>
- Kind: gap | ambiguity | contradiction | inconsistency | remark
- Alternatives considered: <the readings or options>
- Choice: <what the program does>
- Resolved by worked example: yes | no
- Effect: <which outputs could differ under another choice>
```

A gap means the text is silent, an ambiguity means the text admits more than one reading, a contradiction means two parts of the package say different things, an inconsistency means a number or name does not match another part, and a remark is an observation about the text that does not affect the program.
Do not omit entries because the choice seems obvious; the number of entries is measured.
Mark an entry as resolved by the worked example only if you could not decide without it.

## Questions

Work without asking questions where you can.
If you are blocked by something you cannot decide, stop, and end your reply with a numbered list of questions.
Answers will point to specification text only; if the text does not contain an answer, you will be told so and must log a gap and continue.

## Final Report

When you finish, report: whether all tests pass, whether the worked example is reproduced in every number it states, the number of entries in `SPEC_DECISIONS.md` by kind, which package files you read, and your own model name and version if you know them.
