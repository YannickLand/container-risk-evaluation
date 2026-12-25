# Task: Fixtures and Expected Results for a Compose Analysis

You are asked to build a test oracle: a set of small Docker Compose files (fixtures) and, for each fixture, the security-relevant properties ("traits") that a correct analysis of the fixture must report.
The oracle will later be used to test an analysis program whose implementation you do not know and must not try to find out.
The oracle must come from documentation only, so that it is independent of any implementation.

## What You May Use

Use only the files in the `package` directory next to this file.
Do not read any other file on this machine, do not search for or read implementations of analysers for Compose files or for this vocabulary, and do not use network access of any kind (no web fetching or searching, no package downloads).
The only Docker command you may run is `docker compose ... config` as described below.
If you notice that you know of an implementation that maps Compose settings to this trait vocabulary, record it in `DECISIONS.md` and continue from the documents.

| Path | Content |
|---|---|
| `package/compose_reference/*.md` | The Docker Compose reference pages and how-to pages that define the meaning of Compose files (container specification, services, networks, volumes, configs, secrets, fragments, interpolation, merge, extensions, include, profiles, extends). |
| `package/trait_vocabulary.md` | The trait vocabulary: the identifier and the description of every trait that an analysis may report. |
| `package/key_list.md` | The list of Compose keys and features that the oracle must cover, and the outcome classes. |
| `package/engine_reference/runtime_privilege.md` | Docker Engine documentation of runtime privilege and Linux capabilities (added in the second round). |
| `package/author_rulings.md` | Rulings of the human reviewer on the first version; binding in the second round. |
| `package/output_format.md` | The required format of the deliverables. |

## What a Trait Is

A trait is a property of the container configuration of one service.
A trait is present for a service if its description in `trait_vocabulary.md` holds for the effective configuration of that service, that is, the configuration that results after the Compose reference's rules (interpolation, fragments, merging, `extends`, `include`, `profiles`, defaults defined in the reference) have been applied.
A trait is absent otherwise.
The vocabulary defines which traits exist; do not invent traits.
If a Compose setting is security-relevant but no trait in the vocabulary expresses it, the expected result is that no trait is reported for it, and the case is marked as unmodelled (see `output_format.md`).
Traits whose identifiers begin with `dockerfile_` come from the analysis of Dockerfiles; fixtures use `image:` and no `build:`, and these traits must not be expected.

## Deliverables

Create everything in the `oracle` directory next to `package` (create it).

1. `generate.py` (Python 3.10 or later, standard library only): writes all fixtures and `expected_traits.json` deterministically. Rerunning it must reproduce the same files byte for byte.
2. `fixtures/`: the Compose files and any supporting files they need (for example environment files), all written by `generate.py`.
3. `expected_traits.json`: one entry per case in the format of `package/output_format.md`.
4. `reference_status.json`: for every case, the result of running the reference command below (valid or invalid, and the exit status).
5. `DECISIONS.md`: the decision log described below.
6. `README.md`: how to regenerate and validate, at most one page.

## Coverage

- Cover every key and feature of `package/key_list.md` in all the syntax and value variants that the reference documents for it. Where the reference allows several syntaxes for the same setting, include each syntax as a separate case.
- Include negative cases, that is, cases in which a setting is present but, by the description of the vocabulary, no trait must be reported (for example a setting that has its restrictive value), and cases with several settings together.
- Include the evasion variants and the invalid-input probes described in `package/key_list.md`.
- Use one setting per fixture wherever the aim is to attribute a result to that setting, so that a deviation can be traced to one cause. Add a smaller number of combined fixtures.
- Give every case a short unique identifier and a one-line description.

## Reference Command

Every fixture must either pass the reference command, or be marked as an invalid-input probe for which the command is expected to fail.
Run, with the working directory set to `oracle`:

```
docker compose --project-name oracle --project-directory <directory of the file> [--env-file <file>] [--profile <name>] -f <file> config --format json
```

Do not run any other Docker command, and do not pull or start containers.
If the command needs data from the environment, supply it through an environment file in the fixture, never through your own environment.
The expected traits are those of the effective configuration for the service named in the case; the reference output is a check that the fixture means what you think it means.

## The Decision Log

`DECISIONS.md` is part of the result and will be reviewed by a human before the oracle is used.
Add one entry every time the documents do not determine the expected result, every time you had to choose between readings of a trait description or of the reference, every time the vocabulary has no trait for a security-relevant setting, and every time the effect of a setting depends on runtime behaviour that the package documents do not define.
Use this format for each entry:

```
### D<number>: <short title>
- Location: <document and section, or case identifiers>
- Kind: vocabulary gap | description ambiguity | reference ambiguity | runtime default not defined in documents | other
- Alternatives considered: <the readings or options>
- Choice: <what the oracle expects>
- Cases affected: <identifiers>
```

Do not omit entries because the choice seems obvious.
In particular, record your decision on each of these, with your reasons: whether capabilities that a container has without any `cap_add` are traits; what the vocabulary expects for a service that declares no network settings; and what it expects for a service that declares no user.

## Questions

Work without asking questions where you can.
If you are blocked by something you cannot decide, stop and end your reply with a numbered list of questions.
Answers will point to the package documents only; if they do not contain an answer, you will be told so and must log a decision and continue.

## Final Report

When you finish, report: the number of cases by category, the number of entries in `DECISIONS.md` by kind, whether every fixture passes (or fails as intended) the reference command, which package files you read, and your own model name and version if you know them.
