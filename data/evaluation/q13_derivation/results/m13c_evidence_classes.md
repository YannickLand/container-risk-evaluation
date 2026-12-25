# M1.3c: Evidence Required per Assumption (Author-Judged)

The mapping is author-judged and labelled as such. Basis per entry: the assumption description and the standards it originates from in the knowledge base (the first three are shown). Several evidence classes or roles are allowed where the evidence has no single holder; the role column names the stakeholder who typically holds the evidence.

## Evidence Classes

| Class | Evidence |
|---|---|
| A | Deployment descriptor (Compose file) |
| B | Image build definition (Dockerfile) and image metadata |
| C | Image scan, SBOM, or signature verification output |
| D | CI/CD pipeline definition and repository settings |
| E | Host configuration (firewall, security modules, runtime version, file system) |
| F | Orchestrator, management interface, or registry configuration |
| G | Monitoring and logging configuration |
| H | Secrets management configuration and secret scan results |
| I | Organisational document or record (policy, assessment, inventory, audit, procedure) |

## Per Assumption

| Assumption | Category | Description | Evidence class | Typical role | Derivable in principle from Compose or Dockerfile | Remark | Basis (origins) |
|---|---|---|---|---|---|---|---|
| AUTH-1 | Authentication & Access | Authentication for exposed container APIs is enforced | A, F | multiple | no | authentication is configured in the service or a gateway; port publishing does not affect it | CIS 2.7; NIST SP 800-190 4.3.2; OWASP Top 10 D04 |
| AUTH-2 | Authentication & Access | Role-based access control is used for orchestration and container management | F | System Operators | no | role model of the orchestrator or management tool | CIS 2.12; NIST SP 800-190 4.3.1 |
| AUTH-3 | Authentication & Access | Access to container management interfaces (e.g., Docker socket) is restricted | A, E | System Operators | partly (default Docker socket location in Compose mounts) | host permissions on the interface are not in Compose | NIST SP 800-190 4.3.1; CIS 3.23; CIS 3.24 |
| CIC-1 | CI/CD & Supply Chain | The CI/CD pipeline for the app is secured (regarding code repositories, build environments, secrets, vulnerabilities, signing, auditing ...) | D | Container Developers or Security Experts | no | several sub-properties of the pipeline | OWASP cheat sheet rule 13 |
| CIC-2 | CI/CD & Supply Chain | SBOMs are used for the app to track code dependencies | C, D | Container Developers | no | SBOM artefacts of the build | OWASP cheat sheet rule 13 |
| CIC-3 | CI/CD & Supply Chain | Code reviews and automated testing of the app are enforced | D | Container Developers | no | branch protection, review policy, test results | OWASP cheat sheet rule 9 |
| CIC-4 | CI/CD & Supply Chain | Third-party components used by the app are validated | C, D | multiple | no | dependency validation records | OWASP Top 10 D04; OWASP cheat sheet rule 13; CIS 4.11 |
| CIC-5 | CI/CD & Supply Chain | The CI/CD pipeline for the app enables reproducible builds | D | Container Developers | no | build definition, lock files, pinned inputs | CIS 4.7 |
| CIC-6 | CI/CD & Supply Chain | Apps for development and production are not deployed in the same environment | D, I | System Operators | no | environment inventory | NIST SP 800-190 4.4.5; OWASP Top 10 D05 |
| CRM-1 | Compliance & Risk Management | Regular risk assessments of apps and host devices are performed | I | Security Experts | no | risk assessment reports | NIST SP 800-190 6 |
| CRM-2 | Compliance & Risk Management | The operation's asset inventory is maintained | I | System Operators | no | asset inventory | NIST SP 800-190 6 |
| CRM-3 | Compliance & Risk Management | Container security policies along the app lifecycle are documented and enforced | I | Security Experts | no | documented container security policies | NIST SP 800-190 4.3.1; CIS 2.17; CIS 5.2 |
| CRM-4 | Compliance & Risk Management | Periodic audits and reviews of apps and host devices are conducted | I | Security Experts | no | audit and review records | NIST SP 800-190 4.3.1; NIST SP 800-190 4.1.2; NIST SP 800-190 4.4.3 |
| HIS-1 | Host Infrastructure Security | The container runtime on the host device is up to date | E | System Operators | no | runtime version on the host | CIS 1.2.2; NIST SP 800-190 4.5.3; OWASP cheat sheet rule 0 |
| HIS-2 | Host Infrastructure Security | The host device is deployed as an immutable infrastructure (e.g. read-only file system) | E | System Operators | no | host image and file system configuration | NIST SP 800-190 4.5.3; OWASP cheat sheet rule 8; OWASP Top 10 D09 |
| HIS-3 | Host Infrastructure Security | The host device is monitored for unauthorized changes | E, G | System Operators | no | integrity monitoring of the host | NIST SP 800-190 4.5.5 |
| IMG-1 | Container Image Security | App images are scanned for vulnerabilities | C | Container Developers or Security Experts | no (scan output); a Dockerfile lint is an approximation |  | OWASP cheat sheet rule 13; OWASP cheat sheet rule 9; CIS 4.4 |
| IMG-2 | Container Image Security | App uses minimal base images | B | Container Developers | no | there is no baseline for what makes an image 'minimal', so base-image checks were not included | OWASP Top 10 D04; CIS 4.3; NIST SP 800-190 4.1.2 |
| IMG-3 | Container Image Security | App images are signed and verified | C, F | multiple | no | signing keys and verification policy | OWASP cheat sheet rule 13; NIST SP 800-190 4.1.5; CIS 4.2 |
| IMG-4 | Container Image Security | Dockerfiles of the app pin the base image version | B | Container Developers | partly (Dockerfile pinning via Hadolint or similar) | a Compose pin targets the deployed image, not necessarily the Dockerfile base image; a Dockerfile usually adjusts the base image and precedes the Compose file | OWASP cheat sheet rule 9; CIS 6.1; NIST SP 800-190 4.2.2 |
| IMG-5 | Container Image Security | App images are rebuilt and updated regularly | D | multiple | no | rebuild schedule and update records | CIS 4.4; CIS 5.28; OWASP Top 10 D02 |
| IMG-6 | Container Image Security | Device orchestration only uses trusted image registries | F | System Operators | no | there is no baseline for what makes a registry 'trusted'; the registry host in `image` is visible but not its trust | OWASP cheat sheet rule 13; CIS 2.5; CIS 4.5 |
| MON-1 | Monitoring, Detection & Response | Container-level logging is enabled | A, G | Container Developers or System Operators | partly (Compose `logging` as an indication) | the default logging driver is a daemon setting | CIS 1.1; CIS 2.3; NIST SP 800-190 4.4.4 |
| MON-2 | Monitoring, Detection & Response | Processes on the host device are monitored for anomalous behavior | G | System Operators | no | host process monitoring | NIST SP 800-190 4.4.4 |
| MON-3 | Monitoring, Detection & Response | Runtime security tools (e.g. Falco, Trivy) are used | G | System Operators | no | deployed runtime security tools | CIS 2.17; CIS 5.2; CIS 5.22 |
| MON-4 | Monitoring, Detection & Response | Incident response procedures are implemented | I | Security Experts | no | incident response procedures | CIS 4.6; CIS 5.27; NIST SP 800-190 4.4.4 |
| MON-5 | Monitoring, Detection & Response | Logs are centralized and protected | G | System Operators | no | log aggregation and protection | CIS 2.13; NIST SP 800-190 4.4.4; OWASP Top 10 D10 |
| MON-6 | Monitoring, Detection & Response | Decoy containers (honeypots) are deployed on the device to detect malicious activity | G | Security Experts | no | deployed decoys | NIST SP 800-190 4.4.4 |
| MON-7 | Monitoring, Detection & Response | Container API calls and orchestration events are monitored for anomalies | F, G | System Operators | no | audit of API calls and orchestration events | NIST SP 800-190 4.4.4 |
| MON-8 | Monitoring, Detection & Response | Alerts are triggered for unauthorized access attempts to container registries or APIs | G, F | System Operators | no | alert rules for registries and APIs | NIST SP 800-190 4.4.4 |
| NET-1 | Network Security | App container networks are segmented | A | Container Developers or System Operators | yes (Compose networks) | network definitions and per-service network entries | CIS 5.10; CIS 5.30; OWASP cheat sheet rule 5 |
| NET-2 | Network Security | Host-level firewall rules and network policies are applied | E | System Operators | no | firewall rules and network policies of the host | CIS 2.2; CIS 5.14; OWASP cheat sheet rule 5 |
| NET-3 | Network Security | Inter-container communication is encrypted | A, E | multiple | no | TLS settings sit in the application or a mesh; Compose gives no indication of encryption | CIS 7.3; NIST SP 800-190 4.3.3 |
| NET-4 | Network Security | Ingress/egress controls for containers are implemented | E, F | System Operators | no | ingress and egress rules outside the Compose file | OWASP Top 10 D04; CIS 2.2; CIS 5.14 |
| RTS-1 | Runtime Security | App containers are run as non-root user | A, B | Container Developers | yes (Compose `user`, Dockerfile `USER`) | image default user is only visible in the image | OWASP cheat sheet rule 9; CIS 4.1; CIS 5.24 |
| RTS-2 | Runtime Security | App containers use read-only file systems | A | Container Developers | yes (Compose `read_only`) |  | CIS 5.13; OWASP cheat sheet rule 8; OWASP Top 10 D09 |
| RTS-3 | Runtime Security | App containers are deployed with minimal Linux capabilities | A | Container Developers | yes (Compose `cap_drop`, `cap_add`) | effective set also depends on the runtime default | OWASP Top 10 D04; CIS 4.8; CIS 5.4 |
| RTS-4 | Runtime Security | Seccomp is implemented on the device | E | System Operators | no | `security_opt` mostly disables host-side configuration and says nothing about the host; excluded from the verifiable assumptions through traits | OWASP Top 10 D04; CIS 2.17; CIS 5.22 |
| RTS-5 | Runtime Security | AppArmor is implemented on the device | E | System Operators | no | see RTS-4; module must be enabled on the host | OWASP Top 10 D04; CIS 5.2; NIST SP 800-190 4.4.3 |
| RTS-6 | Runtime Security | SELinux is implemented on the device | E | System Operators | no | see RTS-4; module must be enabled on the host | OWASP Top 10 D04; CIS 5.3; NIST SP 800-190 4.4.3 |
| RTS-7 | Runtime Security | App containers have minimal access to host resources | A | Container Developers | partly (vague) | 'minimal' leaves room for interpretation; arguably only the absence of volume, namespace, and device access verifies it; no detector in the evaluated tool | CIS 5.10; CIS 5.11; CIS 5.12 |
| SCM-1 | Secrets & Config Management | Secure secrets management tools (e.g. vaults or secrets manager) are used | A, H | multiple | partly (Compose `secrets`, not sufficient) | Compose `secrets` do not verify the assumption; secret scanning of the application would give more insight | CIS 7.4; NIST SP 800-190 4.1.4; OWASP cheat sheet rule 12 |
| SCM-2 | Secrets & Config Management | Apps do not contain any hardcoded secrets | H | Container Developers | partly (environment values in Compose) | it is difficult to judge whether environment values are actually secrets; code needs a secret scan | CIS 4.10; NIST SP 800-190 4.1.4; OWASP cheat sheet rule 12 |
| SCM-3 | Secrets & Config Management | Secrets at rest and in transit are encrypted | E, H | System Operators | no | encryption at rest and in transit | NIST SP 800-190 4.1.4; OWASP cheat sheet rule 12; OWASP Top 10 D06 |
| SCM-4 | Secrets & Config Management | Automatic secret rotation and revocation policies are implemented | H, I | multiple | no | rotation and revocation policy and tool settings | CIS 7.6; CIS 7.7; CIS 7.8 |

## By Category

| Category | Assumptions | Evidence classes |
|---|---|---|
| Authentication & Access | 3 | A, E, F |
| CI/CD & Supply Chain | 6 | C, D, I |
| Compliance & Risk Management | 4 | I |
| Container Image Security | 6 | B, C, D, F |
| Host Infrastructure Security | 3 | E, G |
| Monitoring, Detection & Response | 8 | A, F, G, I |
| Network Security | 4 | A, E, F |
| Runtime Security | 7 | A, B, E |
| Secrets & Config Management | 4 | A, E, H, I |

Derivable in principle from the Compose file or the Dockerfile: 4 assumptions (NET-1, RTS-1, RTS-2, RTS-3); partly derivable: 6 (AUTH-3, IMG-4, MON-1, RTS-7, SCM-1, SCM-2); not derivable from these artefacts: 35. The evaluated tool has a Compose detector for all 4 (NET-1, RTS-1, RTS-2, RTS-3); partly derivable assumptions have no detector, except that the tool derives IMG-1 from a Dockerfile lint result, which approximates the evidence class C (see M1.3a). Assumptions without a baseline for the property they name (IMG-2 'minimal', IMG-6 'trusted', RTS-7 'minimal') are classified as not or only partly derivable on that ground.

## Override Entries

- One category entry per category resolves every state of the category, including states the tool derives from the artefacts (an override takes precedence over evidence); nine entries cover all 45 assumptions. Category entries therefore encode convenience, not the evidence needed for truthful states.
- To resolve only the Unknown states of a Compose-only service, one individual entry per Unknown state is needed: 42 to 44 entries per service on the development pilot (median 44) and 41 to 44 on the fixtures (see `m13b_summary.md`); 45 entries cover every assumption.
- The Chapter 5 example supplies five entries (two category entries IMG and CIC, three individual entries); they set 17 of 45 states (28 remain Unknown).
- Each override entry stands for evidence of the classes in the table; the number of the 40 assumptions without a working detector that name each class: A 6, B 2, C 3, D 7, E 11, F 7, G 8, H 4, I 7 (an assumption can name several classes).
