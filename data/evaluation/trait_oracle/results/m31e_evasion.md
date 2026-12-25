# M3.1e Results: Critical Settings Through Indirection

Outcome per evasion fixture of the trait oracle: *detected* when the tool reports the critical trait of the setting (`host_pid`, `privileged_flag`, `cap_add_CAP_SYS_PTRACE`, `privileged_host_volume`, `host_network`), *missed* otherwise (with no warning when the tool emits nothing on stderr). Whether the tool reports the same trait set as for the direct form is shown in the last table; differences there that also occur in the direct form are not evasion effects.

| Mechanism | Fixtures | Detected | Missed, no warning | Missed, with warning | Not applicable |
|---|---|---|---|---|---|
| anchors | 6 | 5 | 1 | 0 | 0 |
| extends | 11 | 0 | 11 | 0 | 0 |
| extension fields | 10 | 10 | 0 | 0 | 0 |
| include | 16 | 0 | 13 | 0 | 3 |
| interpolation | 26 | 0 | 25 | 0 | 1 |
| merge keys | 5 | 5 | 0 | 0 | 0 |
| profiles | 15 | 10 | 0 | 0 | 5 |

## By Setting and Mechanism (detected / applicable)

| Setting | anchors | extends | extension fields | include | interpolation | merge keys | profiles |
|---|---|---|---|---|---|---|---|
| privileged (`privileged_flag`) | 1/1 | 0/2 | 2/2 | 0/2 | 0/4 | 1/1 | 2/2 |
| pid (`host_pid`) | 1/2 | 0/3 | 2/2 | 0/3 | 0/4 | 1/1 | 2/2 |
| capability (`cap_add_CAP_SYS_PTRACE`) | 1/1 | 0/2 | 2/2 | 0/2 | 0/4 | 1/1 | 2/2 |
| bind (`privileged_host_volume`) | 1/1 | 0/2 | 2/2 | 0/3 | 0/4 | 1/1 | 2/2 |
| network (`host_network`) | 1/1 | 0/2 | 2/2 | 0/3 | 0/9 | 1/1 | 2/2 |

## Same Trait Set as the Direct Form

| Mechanism | Same trait set | Different | Not comparable |
|---|---|---|---|
| anchors | 5 | 1 | 0 |
| extends | 0 | 11 | 0 |
| extension fields | 10 | 0 | 0 |
| include | 0 | 0 | 13 |
| interpolation | 0 | 25 | 0 |
| merge keys | 5 | 0 | 0 |
| profiles | 10 | 0 | 0 |
