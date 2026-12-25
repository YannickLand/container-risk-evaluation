# M1.1d Results: Input Dependencies

Evaluated image `thesis-factsheet-example:c4936bd` (Python 3.12, Linux, Hadolint 2.12.0); native runs use the Windows virtual environment of the same tool commit (Python 3.14, no Hadolint).

## D1 Positional Mapping of Dockerfiles to Services

| Probe | Compose service order | Dockerfiles | Service with Dockerfile traits | Dockerfile traits per service | IMG-1 state per service |
|---|---|---|---|---|---|
| d1-web-db-one | web, db | 1 | web | web: 2; db: 0 | web: Unknown; db: Unknown |
| d1-db-web-one | db, web | 1 | db | db: 2; web: 0 | db: Unknown; web: Unknown |
| d1-web-db-two | web, db | 2 | web | web: 2; db: 2 | web: Unknown; db: Satisfied |
| d1-db-web-two | db, web | 2 | db | db: 2; web: 2 | db: Unknown; web: Satisfied |
| d1-one-service-two | app | 2 | app | app: 2 | app: Unknown |

## D2 Availability of Hadolint

| Probe | Hadolint visible | Exit | Dockerfile traits | `dockerfile_analyzed` source details | IMG-1 |
|---|---|---|---|---|---|
| d2-hadolint | True | 0 | dockerfile_analyzed, dockerfile_unpinned_packages | `{"service": "analyzer", "tool": "hadolint", "total_findings": 1, "error_count": 0, "warning_count": 1, "info_count": 0}` | Satisfied |
| d2-no-hadolint | False | 0 | dockerfile_analyzed | `{"service": "analyzer", "tool": "hadolint", "available": false}` | Satisfied |
| d2-native | False | 0 | dockerfile_analyzed | `{"service": "analyzer", "tool": "hadolint", "available": false}` | Satisfied |
| d2-clean-hadolint | True | 0 | dockerfile_analyzed, dockerfile_no_findings | `{"service": "app", "tool": "hadolint", "total_findings": 0, "error_count": 0, "warning_count": 0, "info_count": 0}` | Satisfied |
| d2-clean-no-hadolint | False | 0 | dockerfile_analyzed | `{"service": "app", "tool": "hadolint", "available": false}` | Unknown |

## D3 Override Keys, Values, and File Formats

Effect on the 45 assumption states relative to the run without overrides (`d3-baseline`); only the changed assumptions are listed.

| Probe | Exit | Changed assumptions | Note |
|---|---|---|---|
| d3-k-dash | 0 | NET-2=Satisfied | |
| d3-k-underscore | 0 | NET-2=Satisfied | |
| d3-k-iri | 0 | NET-2=Satisfied | |
| d3-k-lower | 0 | none | |
| d3-k-category | 0 | NET-1=Satisfied, NET-2=Satisfied, NET-3=Satisfied, NET-4=Satisfied | |
| d3-k-category-lower | 0 | none | |
| d3-v-lower | 0 | NET-2=Satisfied | |
| d3-v-upper | 0 | NET-2=Satisfied | |
| d3-v-padded | 0 | none | |
| d3-v-invalid | 0 | none | |
| d3-v-empty | 0 | none | |
| d3-unknown-key | 0 | none | |
| d3-malformed-json | 1 | | error:     raise ParserError("while parsing a flow mapping", self.marks[-1], |
| d3-inline-cli | 2 | | error: Error: Invalid value for '--overrides': File '{"NET-2":"Satisfied"}' does not exist. |
| d3-p-cat-then-id | 0 | NET-1=Satisfied, NET-2=Dissatisfied, NET-3=Satisfied, NET-4=Satisfied | |
| d3-p-id-then-cat | 0 | NET-1=Satisfied, NET-2=Dissatisfied, NET-3=Satisfied, NET-4=Satisfied | |
| d3-p-dash-then-underscore | 0 | NET-2=Satisfied | |
| d3-p-underscore-then-dash | 0 | NET-2=Satisfied | |
| d3-p-iri-then-dash | 0 | NET-2=Satisfied | |
| d3-p-dash-then-iri | 0 | NET-2=Satisfied | |
| d3-f-inline-as-json-file | 0 | NET-1=Satisfied, NET-2=Dissatisfied, NET-3=Satisfied, NET-4=Satisfied | |
| d3-f-json-file | 0 | NET-1=Satisfied, NET-2=Dissatisfied, NET-3=Satisfied, NET-4=Satisfied | |
| d3-f-yaml-file | 0 | NET-1=Satisfied, NET-2=Dissatisfied, NET-3=Satisfied, NET-4=Satisfied | |
| d3-f-conf-file | 0 | NET-1=Satisfied, NET-2=Dissatisfied, NET-3=Satisfied, NET-4=Satisfied | |
| d3-f-json-in-conf | 0 | none | |
| d3-f-conf-in-json | 1 | | error: AttributeError: 'str' object has no attribute 'items' |
| d3-c-inline_comment | 0 | none | |
| d3-c-line_comment | 0 | NET-2=Satisfied | |
| d3-c-spaces | 0 | NET-2=Satisfied | |
| d3-c-quoted | 0 | none | |
| d3-c-crlf | 0 | NET-1=Satisfied, NET-2=Satisfied, NET-3=Satisfied, NET-4=Satisfied | |
| d3-c-bom | 0 | none | |
| d3-c-duplicate | 0 | NET-2=Dissatisfied | |
| d3-c-colon | 0 | none | |
| d3-c-trailing_space | 0 | NET-2=Satisfied | |
| d3-c-lowercase_value | 0 | NET-2=Satisfied | |

## D4 Scenario Tie-Break and Export Order

Profiles of cases 7 and 8 of the hand oracle (45 explicit states). Case 8 ties on total score and on exact matches between two scenarios; case 7 is decided by exact matches. The swapped runs use a copy of the knowledge snapshot in which the two tied scenarios exchange positions.

| Probe | Matched scenario |
|---|---|
| d4-case7 | Mixed Scenario |
| d4-case7-swapped | Mixed Scenario |
| d4-case8 | Hardened Scenario |
| d4-case8-swapped | Hybrid Cloud Scenario |

The factsheet contains no indication of a tie: the whole words `tie`, `tied`, `ties` occur 0 times.

## D5 Order of Services and Lists in the Output

A1 variants of every base (single and composed), compared with the base output of the same run set: order of the services in the output, and order of traits, assumption states, and attack actions within a service (all with identical risk content).

| Measure | Variants |
|---|---|
| variants evaluated | 389 |
| service order follows input order | 389 of 389 |
| trait order differs from base | 213 of 389 |
| raw output differs from base | 242 of 389 |
| service order differs from base | 104 of 389 |

Examples: trait order: `F3-single-A1-0`.

## D6 Environment: Native versus Container, Working Directory, Locale, Time Zone, Encoding

| Probe | Exit | Risk content equal to container run | Raw bytes equal | Raw bytes equal after newline normalisation | Note |
|---|---|---|---|---|---|
| d6-F1-container | 0 | yes | yes | yes | |
| d6-F1-native | 0 | yes | no | yes | |
| d6-F2-container | 0 | yes | yes | yes | |
| d6-F2-native | 0 | yes | no | yes | |
| d6-F3-container | 0 | yes | yes | yes | |
| d6-F3-native | 0 | yes | no | yes | |
| d6-F4-container | 0 | yes | yes | yes | |
| d6-F4-native | 0 | yes | no | yes | |
| d6-F5-container | 0 | yes | yes | yes | |
| d6-F5-native | 0 | yes | no | yes | |
| d6-cwd-root | 0 | yes | yes | yes | |
| d6-cwd-fixture | 0 | yes | yes | yes | |
| d6-lc-all-c | 0 | yes | yes | yes | |
| d6-tz | 0 | yes | yes | yes | |
| d6-bom-container | 0 | yes | yes | yes | |
| d6-bom-native | 0 | yes | no | yes | |

## Overview of the Dependencies

| Dependency | Prediction (Card Q1.1) | Observed | Exposed in the factsheet | Documented in the tool documentation |
|---|---|---|---|---|
| D1 Dockerfile to service mapping | 2: reordering services changes which service receives the Dockerfile traits | Confirmed: the Dockerfile follows the position, not the service; a surplus Dockerfile is ignored silently | Partly: source details of Dockerfile traits name the service they were attached to, not the positional rule | Yes (CLI reference, Dockerfile how-to) |
| D2 Hadolint availability | 5: without Hadolint the factsheet records `dockerfile_analyzed` as unavailable and IMG-1 stays Unknown | Confirmed; with Hadolint the same clean Dockerfile gives `dockerfile_no_findings` and IMG-1 Satisfied | Yes: `available: false` in the source details; the Hadolint version is not recorded | Yes (Dockerfile how-to) |
| D3 Overrides | 6: inline comments in `.conf` files are not stripped; keys follow a priority order | Confirmed. Priority: full IRI over underscore form over dash form, individual identifiers over categories, independent of the order in the file. Silently ignored: lower-case keys, unknown keys, padded, empty, and invalid values, quoted values, `:` separators, a BOM before the first key, JSON content in a `.conf` file. Duplicate keys: last wins. `.conf` content in a `.json` file crashes with an `AttributeError`. The CLI rejects inline JSON because `--overrides` must name an existing file | No: the factsheet neither lists overrides nor reports ignored entries | Formats and key forms yes (including inline JSON for the CLI, which fails); priority between key forms, case handling, and comments no |
| D4 Scenario tie-break | not predicted separately (Chapter 5) | Confirmed: exchanging the two tied scenarios in the snapshot changes the match of case 8 from Hardened to Hybrid Cloud; case 7, decided by exact matches, is unchanged | No: nothing in the factsheet indicates a tie | Only as "breaking ties by score" (the order rule is stated in Chapter 5) |
| D5 Order of the output | 1: output key order follows input order | Confirmed: service order follows the input order in every A1 variant; trait order differs from the base in about half of them; the order of assumption states and attack actions never changes; risk content is unchanged | Not applicable | No |
| D6 Environment | not predicted | Native Windows run (Python 3.14) and container run (Python 3.12) give identical risk content for all five bases; raw bytes differ only in line endings (CRLF natively); working directory, locale, time zone, a BOM, and non-ASCII values have no effect. The `factsheet` entry script of the image fails and the package is importable only from the application directory | No | No |
