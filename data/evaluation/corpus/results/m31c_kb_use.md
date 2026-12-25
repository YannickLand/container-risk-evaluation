# M3.1c Dockerfile-Derived Traits and the Knowledge Base

The tool maps 20 Hadolint rules to 18 identifiers and emits two summary traits (`dockerfile_analyzed`, `dockerfile_no_findings`); any other Hadolint rule yields an open-ended identifier `dockerfile_<rule>`. Identifiers the tool can emit with a fixed name: 20.

Used by the knowledge base as a verifier of an assumption or as a required trait of a technique: 1 of 20 (`dockerfile_no_findings`). Referenced anywhere in the snapshot as a trait node: 2 of 20. Dockerfile-related trait identifiers in the snapshot: `dockerfile_analyzed`, `dockerfile_no_findings`.

| Identifier | Hadolint rules | Verifier of | Required by techniques |
|---|---|---|---|
| `dockerfile_add_vs_copy` | DL3020 | - | - |
| `dockerfile_analyzed` | summary trait | - | - |
| `dockerfile_apk_cache` | DL3019 | - | - |
| `dockerfile_apt_cleanup` | DL3009 | - | - |
| `dockerfile_invalid_base_image` | DL3026 | - | - |
| `dockerfile_invalid_port` | DL3011 | - | - |
| `dockerfile_json_cmd_format` | DL3025 | - | - |
| `dockerfile_latest_tag` | DL3007 | - | - |
| `dockerfile_maintainer_deprecated` | DL4000 | - | - |
| `dockerfile_no_findings` | summary trait | IMG-1 (presence) | - |
| `dockerfile_pipefail_missing` | DL4006 | - | - |
| `dockerfile_recommended_packages` | DL3015 | - | - |
| `dockerfile_root_user` | DL3002 | - | - |
| `dockerfile_sudo_usage` | DL3004 | - | - |
| `dockerfile_unpinned_packages` | DL3008, DL3013, DL3018 | - | - |
| `dockerfile_unquoted_variable` | SC2086 | - | - |
| `dockerfile_unsafe_word_splitting` | SC2046 | - | - |
| `dockerfile_untagged_image` | DL3006 | - | - |
| `dockerfile_upgrade_packages` | DL3005 | - | - |
| `dockerfile_wget_curl_both` | DL4001 | - | - |
