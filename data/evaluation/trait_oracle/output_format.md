# Output Format

## `expected_traits.json`

A JSON array (UTF-8, two-space indentation, keys sorted, final newline). Each element describes one case:

```
{
  "id": "<unique identifier, ASCII letters, digits, hyphen>",
  "description": "<one line>",
  "category": "mapped" | "negative" | "unmodelled" | "combined" | "evasion" | "invalid",
  "key": "<the key or feature of key_list.md that the case covers>",
  "compose_file": "fixtures/<file>",
  "supporting_files": ["fixtures/<file>", ...],
  "reference_options": {"env_file": "<fixture path or null>", "profiles": ["<name>", ...]},
  "service": "<name of the service to analyse>",
  "reference_status": "valid" | "invalid",
  "expected_traits": ["<trait identifier>", ...],
  "effective_setting": "<what the reference says the effective configuration is, in one or two sentences>",
  "sources": ["<document file name>#<section heading>", ...],
  "rationale": "<why these traits and no others; for unmodelled cases, which security-relevant setting has no trait>"
}
```

Rules:

- `expected_traits` is the complete list of traits (closed world) that a correct analysis reports for the service of the case, sorted alphabetically, using the identifiers of `trait_vocabulary.md`. A trait that is not listed must not be reported. For `invalid` cases it is empty.
- `category` values: `mapped` (the setting has a trait and the trait is expected), `negative` (the setting is present but no trait is expected because of its value or its scope), `unmodelled` (the setting is security-relevant but the vocabulary has no trait for it), `combined` (several settings together), `evasion` (the same effective setting expressed through a more indirect mechanism, the expected traits being those of the effective configuration), `invalid` (the input is invalid Compose input).
- `reference_status` is `invalid` only for cases whose reference command is expected to fail.
- `sources` names the package documents and the section headings that justify the expectation.

## `reference_status.json`

A JSON object keyed by case identifier: `{"<id>": {"status": "valid" | "invalid", "exit_status": <integer>}}`, produced by running the reference command for every case.
