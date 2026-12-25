# Specification Decisions

No prior implementation of this calculation was seen or recalled for this task.
The decisions below use the written procedure and the supplied data; the worked example was checked after implementing the calculation.

### D1: A rule with zero total weight
- Location: `chapter5_extract.tex`, Rating Values and Calculation Rules; `rule_export.jsonld`, Ptrace Process Discovery exploitability rule.
- Kind: ambiguity
- Alternatives considered: Apply the thresholds directly to the score and total weight; normalise by total weight, leaving a zero-weight rule without a defined band.
- Choice: Compare the exact score to the exact thresholds without division. Both thresholds are zero, so the first inclusive condition applies and the rating is Low.
- Resolved by worked example: no
- Effect: The alternative could leave a technique unrated or change its exploitability, likelihood and risk results.

### D2: Which scenario order is used
- Location: `chapter5_extract.tex`, Scenario Matching and Attack-Action Selection; `snapshot_schema.md`, Format; `interface.md`, `scenario`.
- Kind: ambiguity
- Alternatives considered: Interpret the first scenario encountered as the first scenario node in `@graph`, or the first scenario after traversing another node's links. The interface explicitly excludes output sort order.
- Choice: Preserve the relative order of scenario nodes in the risk export and use it only after comparing points and exact matches.
- Resolved by worked example: no
- Effect: Exact ties can lead to different scenarios, ratings, actions and treatments.

### D3: Snapshot relation scope for ignored traits
- Location: `interface.md`, `states`; `snapshot_schema.md`, Risk Export.
- Kind: ambiguity
- Alternatives considered: Count only verification and required-trait links, count any relation targeting a deployment trait, or treat the declaration of a trait node as sufficient.
- Choice: Count any relation to a `ContainerDeploymentTrait` node, including a treatment's implementation link; a declaration alone is not a relation.
- Resolved by worked example: no
- Effect: A deployment trait linked only by a treatment is recognised; a declared but unlinked trait would be reported as ignored.

### D4: Repeated trait names
- Location: `interface.md`, `states`, `actions`, `treatments` and `all` trait lists.
- Kind: ambiguity
- Alternatives considered: Report every supplied unrecognised occurrence or deduplicate it before reporting.
- Choice: Preserve duplicate unrecognised names in the sorted output list; perform presence checks on the set of names.
- Resolved by worked example: no
- Effect: Duplicate unrecognised traits can appear more than once in `ignored_traits`; calculated states and action selection do not change.

### D5: Canonical versus exported trait inventory
- Location: `chapter5_extract.tex`, Phase II and Threat Techniques and Deployment Traits; `snapshot_schema.md`, Risk Export.
- Kind: inconsistency
- Alternatives considered: Recognise all 66 traits mentioned for CSRO or recognise only the traits present in snapshot relations.
- Choice: The export has 18 trait nodes; recognise linked traits from the exports without completing the inventory from the chapter or ontology.
- Resolved by worked example: no
- Effect: Canonical traits outside the exports do not affect the calculation and are reported as ignored if supplied.

### D6: The reported Dockerfile finding is not in the snapshot
- Location: `chapter5_extract.tex`, End-to-End Application of the Running Example; `risk_export.jsonld`, deployment trait nodes and relations.
- Kind: inconsistency
- Alternatives considered: Register `dockerfile_unpinned_packages` from the example or treat it as an input trait with no relation in the export.
- Choice: Report it as ignored when supplied. The independent program accepts extracted traits, not Dockerfiles; it does not create missing relations.
- Resolved by worked example: no
- Effect: The name appears in `ignored_traits` but does not change any stated calculation numbers.

### D7: Canonical versus exported impacts and risks
- Location: `chapter5_extract.tex`, Impacts and Knowledge Snapshot and Integration Boundary; `appendix_extract.tex`, CSRO Impacts and Context Scenarios; `snapshot_schema.md`, Risk Export.
- Kind: remark
- Alternatives considered: Collapse the graph to the 16 canonical impacts and risks, or use the 352 impact and risk instances constructed for particular scenarios.
- Choice: The chapter explains the expansion; follow the exported identifiers and relations without collapsing them. Only `ratings` with `profile` input groups consequences by impact rating as required by the interface.
- Resolved by worked example: no
- Effect: Treating the counts as interchangeable would give wrong impact identifiers and `risks_checked`.

### D8: Negligible is not a risk level
- Location: `appendix_extract.tex`, Ontology Schema class inventory; `chapter5_extract.tex`, rating values and risk matrix.
- Kind: contradiction
- Alternatives considered: Allow Negligible as a risk level as suggested by the appendix description, or separate impact ratings and risk levels as in the main rating table.
- Choice: Negligible is an impact rating only; use the results of the snapshot's risk matrix.
- Resolved by worked example: no
- Effect: An additional risk level would change the output vocabulary; no snapshot matrix entry emits it.

### D9: Names of unlabelled rating nodes
- Location: `interface.md`, General; `snapshot_schema.md`, rating member rows of both exports.
- Kind: gap
- Alternatives considered: Print raw compact identifiers, mechanically transform identifier strings, or explicitly map unlabelled rating members to the specification's names.
- Choice: Use the specified names for the documented unlabelled members and snapshot labels for the labelled members. Rule pairings and results still come from the snapshot relations.
- Resolved by worked example: no
- Effect: Other choices could print compact identifiers or values such as `LowExploitability` rather than `Low`.

### D10: Stored versus regenerated treatment links
- Location: `chapter5_extract.tex`, Risk Treatments and Factsheet Assembly and Treatment Selection; `interface.md`, `treatments` and `link_check`.
- Kind: ambiguity
- Alternatives considered: Regenerate the links whenever calculating treatments, or filter the links produced by the export and regenerate only to check them.
- Choice: Use the stored `isTreatedBy` links in `treatments` and `all`, then filter on deployment states. Independently derive positive-weight links for `link_check`.
- Resolved by worked example: no
- Effect: Differences between derivation and stored links would be visible in `link_check` and could affect which treatments are returned. The supplied snapshot has no differences.

### D11: Risks with multiple or no technique origins
- Location: `interface.md`, `link_check`; `chapter5_extract.tex`, Construction of the scenario-specific risk export algorithm.
- Kind: gap
- Alternatives considered: Require exactly one technique per risk, or accumulate candidate treatments from all incoming action-to-impact relations and use an empty set if none exists.
- Choice: Compare each exported risk against the union of derived links, with the empty union used for an unreferenced risk.
- Resolved by worked example: no
- Effect: This affects comparisons for differently shaped snapshots; all supplied risks have one action and one impact origin.

### D12: Incomplete or ill-shaped input
- Location: `interface.md`, General and command input definitions.
- Kind: gap
- Alternatives considered: Supply defaults for missing fields not declared optional, or reject input that does not provide the specified types and complete profiles. Unspecified extra keys could be rejected or ignored.
- Choice: Validate the fields described by the interface and report missing or ill-shaped fields at status 2. Only `overrides` may be omitted where present in the input format. Ignore additional keys; enforce the exclusive choice of `scenario` and `profile` for `ratings`.
- Resolved by worked example: no
- Effect: Malformed shapes do not produce partial results or silently default missing deployment states. Missing assignments in snapshot scenarios, by contrast, default to Unknown as specified.

### D13: Malformed JSON without a complete value
- Location: `interface.md`, General error reporting.
- Kind: gap
- Alternatives considered: Print only a parser position, print the entire input, or name the offending token or nearby text when there is no complete JSON value.
- Choice: Show the invalid constant or a short excerpt beginning at the parser position, or say `end of input` if it is missing; include the location when available.
- Resolved by worked example: no
- Effect: Changes diagnostic text only.

### D14: JSON objects with duplicate keys
- Location: `interface.md`, General JSON document format.
- Kind: gap
- Alternatives considered: Reject repeated JSON members or use the JSON parser's last-value semantics.
- Choice: Use standard-library last-value semantics for repeated members; individual versus category precedence is applied after parsing and does not depend on member order.
- Resolved by worked example: no
- Effect: Repeated instances of the same key can change the supplied trait list, override, or profile under a different parsing policy.

### D15: Library input for the input-free command
- Location: `interface.md`, General library interface and `link_check`.
- Kind: gap
- Alternatives considered: Export `link_check(snapshot)` or accept the same two arguments as the input-bearing commands and pass `None`.
- Choice: Export `link_check(None, snapshot)` to keep the specified input-plus-snapshot call convention; omit the CLI input argument.
- Resolved by worked example: no
- Effect: Affects library callers only.

### D16: Ratings are available through this program, not stored results
- Location: `chapter5_extract.tex`, Knowledge Snapshot and Integration Boundary; `snapshot_schema.md`, Risk Export; `interface.md`, `all`.
- Kind: remark
- Alternatives considered: Use the environment described in the chapter with stored ratings, or derive the same scenario-specific quantities from the supplied data with those properties removed.
- Choice: Reconstruct ratings from the selected scenario's profile and the supplied rules, without substituting the evaluated deployment profile.
- Resolved by worked example: no
- Effect: The results remain scenario-specific as required; requiring stored results would prevent valid calculations on the supplied exports.

### D17: Source listing omitted
- Location: `chapter5_extract.tex`, Knowledge Snapshot and Integration Boundary, reference to the exploitability-scoring listing.
- Kind: remark
- Alternatives considered: Require the omitted listing or use the written scoring rules and export algorithm.
- Choice: Use the text and the supplied exports; the omitted listing adds no required input.
- Resolved by worked example: no
- Effect: None for the supplied calculation.

### D18: Shared Moderate node has different type order
- Location: `snapshot_schema.md`, Format; both JSON-LD exports, `csro:Moderate`.
- Kind: remark
- Alternatives considered: Use the first type only or treat type membership as unordered as the schema specifies.
- Choice: Accept a scalar or list for type membership and do not assign precedence to list order.
- Resolved by worked example: no
- Effect: None; a first-only reading could omit the node from either the impact-rating or risk-level domain.
