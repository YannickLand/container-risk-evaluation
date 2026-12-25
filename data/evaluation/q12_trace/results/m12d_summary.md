# M1.2d Conflict Probe: Override Against Artefact Evidence

Evaluated image `thesis-factsheet-example:c4936bd`. For each of the five artefact-derivable assumptions an override that contradicts the evidence in the Compose file or the Dockerfile. *Override wins* means that the factsheet reports the override state. *Factsheet marker* is any of the words conflict, contradict, override, or manual that appears in the factsheet of the conflict run but not in the factsheet of the run without the override.

| Probe | Assumption | Case | State from the artefact alone | Override | State in the factsheet | Override wins | Evidence trait still listed | Factsheet marker |
|---|---|---|---|---|---|---|---|---|
| c-rts1 | RTS-1 | evidence Satisfied (non-root user), override Dissatisfied | Satisfied | Dissatisfied | Dissatisfied | yes | yes | none |
| c-rts2 | RTS-2 | evidence Satisfied (read-only), override Dissatisfied | Satisfied | Dissatisfied | Dissatisfied | yes | yes | none |
| c-rts3-a | RTS-3 | evidence Satisfied (drop all), override Dissatisfied | Satisfied | Dissatisfied | Dissatisfied | yes | yes | none |
| c-rts3-b | RTS-3 | evidence Dissatisfied (NET_ADMIN), override Satisfied | Dissatisfied | Satisfied | Satisfied | yes | yes | none |
| c-net1-a | NET-1 | evidence Satisfied (internal network), override Dissatisfied | Satisfied | Dissatisfied | Dissatisfied | yes | yes | none |
| c-net1-b | NET-1 | evidence Dissatisfied (default network), override Satisfied | Dissatisfied | Satisfied | Satisfied | yes | yes | none |
| c-img1-a | IMG-1 | evidence Satisfied (clean Hadolint run), override Dissatisfied | Satisfied | Dissatisfied | Dissatisfied | yes | yes | none |
| c-img1-b | IMG-1 | evidence Unknown (findings), override Satisfied | Unknown | Satisfied | Satisfied | yes | yes | none |

Override wins in 8/8 (100.0%) of the probes; the factsheet shows no marker of the conflict in 8/8 (100.0%); in 8/8 (100.0%) the states equal those of a run with the override and no artefact evidence (the evidence has no effect on the output).
