# Trait Vocabulary

Each row is one trait that an analysis may report for a service: its identifier and its description.

| Trait identifier | Description |
|---|---|
| `cap_add` | Adding Linux capabilities to a container |
| `cap_add_ALL` | Adding all Linux capabilities to a container (equivalent to privileged mode) |
| `cap_add_CAP_AUDIT_CONTROL` | Adding CAP_AUDIT_CONTROL capability to control kernel audit subsystem |
| `cap_add_CAP_AUDIT_READ` | Adding CAP_AUDIT_READ capability to read audit log via multicast netlink socket |
| `cap_add_CAP_AUDIT_WRITE` | Adding CAP_AUDIT_WRITE capability to write records to kernel audit log |
| `cap_add_CAP_BLOCK_SUSPEND` | Adding CAP_BLOCK_SUSPEND capability to employ features that can block system suspend |
| `cap_add_CAP_BPF` | Adding CAP_BPF capability to employ privileged BPF operations |
| `cap_add_CAP_CHECKPOINT_RESTORE` | Adding CAP_CHECKPOINT_RESTORE capability to checkpoint and restore processes |
| `cap_add_CAP_CHOWN` | Adding CAP_CHOWN capability to make arbitrary changes to file UIDs and GIDs |
| `cap_add_CAP_DAC_OVERRIDE` | Adding CAP_DAC_OVERRIDE capability to bypass file read, write, and execute permission checks |
| `cap_add_CAP_DAC_READ_SEARCH` | Adding CAP_DAC_READ_SEARCH capability to bypass file read permission checks and directory read and execute permission checks |
| `cap_add_CAP_FOWNER` | Adding CAP_FOWNER capability to bypass permission checks on operations that normally require the filesystem UID of the process to match the UID of the file |
| `cap_add_CAP_FSETID` | Adding CAP_FSETID capability to don't clear set-user-ID and set-group-ID mode bits when a file is modified |
| `cap_add_CAP_IPC_LOCK` | Adding CAP_IPC_LOCK capability to lock memory (mlock, mlockall, mmap, shmctl) |
| `cap_add_CAP_IPC_OWNER` | Adding CAP_IPC_OWNER capability to bypass permission checks for operations on System V IPC objects |
| `cap_add_CAP_KILL` | Adding CAP_KILL capability to bypass permission checks for sending signals |
| `cap_add_CAP_LEASE` | Adding CAP_LEASE capability to establish leases on arbitrary files |
| `cap_add_CAP_LINUX_IMMUTABLE` | Adding CAP_LINUX_IMMUTABLE capability to set the FS_APPEND_FL and FS_IMMUTABLE_FL inode flags |
| `cap_add_CAP_MAC_ADMIN` | Adding CAP_MAC_ADMIN capability to allow MAC configuration or state changes |
| `cap_add_CAP_MAC_OVERRIDE` | Adding CAP_MAC_OVERRIDE capability to override Mandatory Access Control (MAC) |
| `cap_add_CAP_MKNOD` | Adding CAP_MKNOD capability to create special files using mknod |
| `cap_add_CAP_NET_ADMIN` | Adding the CAP_NET_ADMIN capability to a container |
| `cap_add_CAP_NET_BIND_SERVICE` | Adding CAP_NET_BIND_SERVICE capability to bind a socket to Internet domain privileged ports (port numbers less than 1024) |
| `cap_add_CAP_NET_BROADCAST` | Adding CAP_NET_BROADCAST capability to make socket broadcasts and listen to multicasts |
| `cap_add_CAP_NET_RAW` | Adding CAP_NET_RAW capability to use RAW and PACKET sockets |
| `cap_add_CAP_PERFMON` | Adding CAP_PERFMON capability to employ various performance-monitoring mechanisms |
| `cap_add_CAP_SETFCAP` | Adding CAP_SETFCAP capability to set file capabilities |
| `cap_add_CAP_SETGID` | Adding CAP_SETGID capability to make arbitrary manipulations of process GIDs and supplementary GID list |
| `cap_add_CAP_SETPCAP` | Adding CAP_SETPCAP capability to modify process capabilities |
| `cap_add_CAP_SETUID` | Adding CAP_SETUID capability to make arbitrary manipulations of process UIDs |
| `cap_add_CAP_SYSLOG` | Adding CAP_SYSLOG capability to perform privileged syslog operations |
| `cap_add_CAP_SYS_ADMIN` | Adding the CAP_SYS_ADMIN capability to a container |
| `cap_add_CAP_SYS_BOOT` | Adding CAP_SYS_BOOT capability to use reboot and kexec_load system calls |
| `cap_add_CAP_SYS_CHROOT` | Adding CAP_SYS_CHROOT capability to use chroot system call |
| `cap_add_CAP_SYS_MODULE` | Adding CAP_SYS_MODULE capability to load and unload kernel modules |
| `cap_add_CAP_SYS_NICE` | Adding CAP_SYS_NICE capability to raise process nice value and change the nice value for arbitrary processes |
| `cap_add_CAP_SYS_PACCT` | Adding CAP_SYS_PACCT capability to use acct system call |
| `cap_add_CAP_SYS_PTRACE` | Adding CAP_SYS_PTRACE capability to trace arbitrary processes using ptrace |
| `cap_add_CAP_SYS_RAWIO` | Adding CAP_SYS_RAWIO capability to perform I/O port operations and access /proc/kcore |
| `cap_add_CAP_SYS_RESOURCE` | Adding CAP_SYS_RESOURCE capability to override resource limits |
| `cap_add_CAP_SYS_TIME` | Adding CAP_SYS_TIME capability to set system clock and real-time hardware clock |
| `cap_add_CAP_SYS_TTY_CONFIG` | Adding CAP_SYS_TTY_CONFIG capability to use vhangup and employ various privileged ioctl operations on virtual terminals |
| `cap_add_CAP_WAKE_ALARM` | Adding CAP_WAKE_ALARM capability to trigger something that will wake up the system |
| `cap_drop` | Dropping Linux capabilities from a container |
| `cap_drop: ALL` | Docker deployment trait to drop all Linux capabilities. |
| `container_image_name` | Container image identifier and name specification |
| `depends_on` | Container has dependencies on other containers or services |
| `device_access` | Container has access to host devices |
| `dockerfile_analyzed` | Container image has been analyzed for vulnerabilities with vulnerability scanner |
| `dockerfile_no_findings` | Container image vulnerability analysis found zero security findings |
| `dockerfile_template` | Container image built from a Dockerfile template |
| `external_network` | Container is connected to external network interfaces |
| `host-level_firewall` | Host-level firewall rules and network policies are configured and active |
| `host_cgroup` | Container shares cgroup namespace with host |
| `host_network` | Container uses host network namespace |
| `host_pid` | Container shares PID namespace with host |
| `internal_network` | Container is connected to internal network interfaces only |
| `internal_port` | Container exposes ports only to internal networks |
| `layer2_network` | Container has layer 2 network connectivity |
| `named_volume` | Container uses Docker named volumes for data persistence |
| `non-root_user` | Container runs with non-root user privileges |
| `privileged_flag` | Container is run in privileged mode with extended capabilities |
| `privileged_host_volume` | Container mounts privileged host directories as volumes |
| `privileged_port` | Container binds to privileged ports (below 1024) |
| `proxy-redirect_network` | Container network traffic is routed through a proxy or redirect service |
| `read_only_filesystem` | Container filesystem is mounted as read-only |
