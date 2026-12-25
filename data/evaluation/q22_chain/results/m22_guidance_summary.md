# M2.2a Guidance Coverage over the 45 Treatments

Treatments with an implementing trait: 5 of 45; with a guideline link: 5; with both: 4. 4 guideline nodes exist.

| Treatment | Addresses | Implementing trait | Guideline |
|---|---|---|---|
| ConfigureHostFirewall | NET_2 | host-level_firewall | GuidelineNetworking |
| EnableReadOnlyFilesystem | RTS_2 | read_only_filesystem | GuidelineFilesystem |
| MinimizeCapabilities | RTS_3 | cap_drop_all | GuidelineCapabilities |
| RunAsNonRootUser | RTS_1 | non-root_user | GuidelineUserConfiguration |
| ScanContainerImages | IMG_1 | dockerfile_no_findings, dockerfile_analyzed | none |
| SegmentNetworks | NET_1 | none | GuidelineNetworking |

Guideline links (checked on 2026-12-19; redirects are followed):

| Guideline | URL | Status | Final URL | Fragment present | Page title |
|---|---|---|---|---|---|
| GuidelineCapabilities | https://docs.docker.com/engine/reference/run/#runtime-privilege-and-linux-capabilities | 200 | https://docs.docker.com/engine/containers/run/ | True | Running containers | Docker Docs |
| GuidelineFilesystem | https://docs.docker.com/engine/reference/run/#read-only-containers | 200 | https://docs.docker.com/engine/containers/run/ | False | Running containers | Docker Docs |
| GuidelineNetworking | https://docs.docker.com/network/bridge/ | 200 | https://docs.docker.com/engine/network/drivers/bridge/ |  | Bridge network driver | Docker Docs |
| GuidelineUserConfiguration | https://docs.docker.com/develop/dev-best-practices/#how-to-keep-your-images-small | 200 | https://docs.docker.com/build/building/best-practices/ | False | Building best practices | Docker Docs |
