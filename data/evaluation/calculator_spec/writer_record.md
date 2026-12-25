# Record of the Calculator Writing Run

## Set-up

- Date: 2026-12-13.
- Writer: sub-agent run on the model named by the author, `gpt-6.2-sol` (selected by the author because the metric cards were drafted with Claude Sonnet 5.5; the agent itself could not report its model name or version).
- Context: fresh context; working directory `calculator_workspace` outside both repositories, containing the writer instructions (`writer_readme.md`) and the package (`manifest.json` lists the provenance and hashes).
- Settings: defaults of the agent tool; no model parameters were set.
- Author decisions before delegation: worked example included; precomputed ratings stripped from the risk export copy; Chapter 5 text kept verbatim (including the CSRO repository URL and meeting codes); snapshot order described neutrally; delivery to `data/evaluation/calculator/`.

## Prompt

```
Your working directory is <git>/temp\calculator_workspace. Read README.md in that directory and follow it exactly; it describes the task, the allowed inputs, the deliverables, and the decision log. Read and write only inside <git>/temp\calculator_workspace: do not read, list, or search any parent directory or any other path on this machine, and do not use network access (no web fetching or searching, no package installation). Run Python and tests only with the Python standard library. When finished, give the final report that README.md asks for.
```

## Outcome

- One turn, about 7 minutes. No clarifying questions were asked.
- The writer reports 9 tests passing (reproduced by the assistant), all seven commands exercised, the worked example reproduced in every stated number including all 45 appendix rows, and all 352 stored treatment-link sets equal to the set derived from the weights.
- Decision log: 18 entries (6 gaps, 5 ambiguities, 1 contradiction, 2 inconsistencies, 4 remarks). Entries that bear on the sufficiency measure of the specification: D1 (a rule whose weights are all zero, Ptrace Process Discovery exploitability), D2 (order for the final tie-break), D5 and D6 (trait inventory in Chapter 5 versus the export), D8 (Negligible as a risk level in the appendix inventory); D9, D12--D15 concern the interface written by the assistant, not Chapter 5.
- Files read, as reported by the writer: the interface, the snapshot structure, the two specification extracts, and the two snapshot files; the ontology was not read.
- Isolation: the session store of the assistant does not expose the sub-agent's tool calls, so the absence of reads outside the workspace rests on the writer's report and has not been audited independently.

## Delivered Files

The delivered program is `data/evaluation/calculator/` (copied unchanged from the workspace, bytecode removed). Its README describes running it from the workspace root, where the package directory sits next to it; in the repository, run it from `data/evaluation` with the snapshot paths of a rebuilt package. The program has not been committed; the author reviews the code for faithfulness to the specification and commits it, and the commit hash is recorded before the first comparison.
