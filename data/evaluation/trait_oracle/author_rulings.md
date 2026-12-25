# Author Rulings

These rulings come from the human reviewer of the first version of the oracle.
They are binding and replace the corresponding decisions of the first version.
Where a ruling confirms a decision, the decision stays.
Record in `DECISIONS.md` which earlier entries a ruling supersedes, and add entries for new judgement points that a ruling creates.

## R1: Capabilities of a container (replaces D1)

A container has Docker's default capability set even when no `cap_add` is given, unless capabilities are dropped.
The set is listed in `package/engine_reference/runtime_privilege.md` (the first table of the capability section).
The oracle therefore expects the capability traits (`cap_add_CAP_<NAME>`) of the effective capability set of the service, where the effective set follows the engine documentation in that file: the default set, reduced by `cap_drop`, extended by `cap_add`, and all capabilities for a privileged container.
Decide from the documents how `cap_drop`, `cap_add`, `ALL`, and privileged mode combine, and log each decision.
The generic traits `cap_add`, `cap_drop`, `cap_add_ALL`, and `cap_drop: ALL` describe explicit Compose settings; decide from their descriptions when they apply and log it.
Update all cases accordingly, including cases whose purpose is another key (for example, a service without any capability setting now has the default capability traits).

## R2: Networks (replaces D30; confirms D6)

The default network of a service without network settings is external (confirmed).
Defensive rule: every network attachment is considered external until the configuration explicitly marks it internal (`internal: true` or an equivalent documented setting) without contradicting an external association.
A service with no network at all (`network_mode: none`) has neither trait.
`internal_network` applies only if all attachments of the service are explicitly internal.
Apply the same defensive rule to attachments through `network_mode: service:<name>` and `container:<name>` (inherit the donor's classification if the donor is in the file; otherwise treat as external), and to top-level network drivers (a driver that provides no connectivity at all, such as `none`, is not external).
Log each decision that this rule requires.

## R3: Users (confirms D7 and D8)

A user name other than `root` is not sufficient for `non-root_user`: the name is resolved in the image, where a name other than `root` can map to UID 0.
Only an explicit UID above zero counts.
Keep the decisions.

## R4: Image trait (confirms D40)

Keep `container_image_name` for every active service with an image.
(The analysis may not use this trait for attack matching; that is not the oracle's concern.)

## R5: Privileged host directories (replaces D18 and part of D21)

A bind mount (including a named volume whose driver options bind it to a host path) exposes a privileged host directory if the host source path is declared absolute, that is, starts with `/`.
Every absolute host path counts, not only well-known ones: for example `/var` and `/var/run/docker.sock` are as critical as `/etc`.
A source containing a `..` path segment counts as well, because it can reach directories outside the project.
A relative source without `..` segments (for example `./data`) stays inside the project directory and does not count.
A source beginning with `~` resolves to the home directory outside the project directory; apply the principle that a source leading outside the project directory counts, and log the decision.
Named volumes without a host binding do not count.
Update the cases that use host paths so that they cover absolute paths other than `/etc`, `..` paths, and relative paths.

## R6: Confirmed without change

D25 and D26 (the threshold for privileged ports is 1024, based on general recommendation), D32 (layer-two networks), D44 (invalid probes follow the reference command).
