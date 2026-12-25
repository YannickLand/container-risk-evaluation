# Docker Engine Documentation: Runtime Privilege and Linux Capabilities

Source: https://docs.docker.com/engine/containers/run/ (section "Runtime privilege and Linux capabilities"), retrieved 2026-12-13; sha256 of the retrieved page: d98ceb54be7d6528def4ccf96ac6336ca63e47a1f9c61561c5cf1390c4035bb9. The section was converted from HTML to text; table cells are separated by vertical bars.

## Runtime privilege and Linux capabilities

 |
 | Option | Description
 | --cap-add | Add Linux capabilities
 | --cap-drop | Drop Linux capabilities
 | --privileged | Give extended privileges to this container
 | --device=[] | Allows you to run devices inside the container without the --privileged flag.
By default, Docker containers are "unprivileged" and cannot, for
example, run a Docker daemon inside a Docker container. This is because
by default a container is not allowed to access any devices, but a
"privileged" container is given access to all devices (see
the documentation on cgroups devices).
The --privileged flag gives all capabilities to the container. When the operator
executes docker run --privileged, Docker enables access to all devices on
the host, and reconfigures AppArmor or SELinux to allow the container
nearly all the same access to the host as processes running outside
containers on the host. Use this flag with caution.
For more information about the --privileged flag, see the
docker run reference.
If you want to limit access to a specific device or devices you can use
the --device flag. It allows you to specify one or more devices that
will be accessible within the container.

$ docker run --device=/dev/snd:/dev/snd ...

By default, the container will be able to read, write, and mknod these devices.
This can be overridden using a third :rwm set of options to each --device flag:

$ docker run --device=/dev/sda:/dev/xvdc --rm -it ubuntu fdisk  /dev/xvdc

Command (m for help): q
$ docker run --device=/dev/sda:/dev/xvdc:r --rm -it ubuntu fdisk  /dev/xvdc
You will not be able to write the partition table.

Command (m for help): q

$ docker run --device=/dev/sda:/dev/xvdc:w --rm -it ubuntu fdisk  /dev/xvdc
    crash....

$ docker run --device=/dev/sda:/dev/xvdc:m --rm -it ubuntu fdisk  /dev/xvdc
fdisk: unable to open /dev/xvdc: Operation not permitted

In addition to --privileged, the operator can have fine grain control over the
capabilities using --cap-add and --cap-drop. By default, Docker has a default
list of capabilities that are kept. The following table lists the Linux capability
options which are allowed by default and can be dropped.
 |
 | Capability Key | Capability Description
 | AUDIT_WRITE | Write records to kernel auditing log.
 | CHOWN | Make arbitrary changes to file UIDs and GIDs (see chown(2)).
 | DAC_OVERRIDE | Bypass file read, write, and execute permission checks.
 | FOWNER | Bypass permission checks on operations that normally require the file system UID of the process to match the UID of the file.
 | FSETID | Don't clear set-user-ID and set-group-ID permission bits when a file is modified.
 | KILL | Bypass permission checks for sending signals.
 | MKNOD | Create special files using mknod(2).
 | NET_BIND_SERVICE | Bind a socket to internet domain privileged ports (port numbers less than 1024).
 | NET_RAW | Use RAW and PACKET sockets.
 | SETFCAP | Set file capabilities.
 | SETGID | Make arbitrary manipulations of process GIDs and supplementary GID list.
 | SETPCAP | Modify process capabilities.
 | SETUID | Make arbitrary manipulations of process UIDs.
 | SYS_CHROOT | Use chroot(2), change root directory.
The next table shows the capabilities which are not granted by default and may be added.
 |
 | Capability Key | Capability Description
 | AUDIT_CONTROL | Enable and disable kernel auditing; change auditing filter rules; retrieve auditing status and filtering rules.
 | AUDIT_READ | Allow reading the audit log via multicast netlink socket.
 | BLOCK_SUSPEND | Allow preventing system suspends.
 | BPF | Allow creating BPF maps, loading BPF Type Format (BTF) data, retrieve JITed code of BPF programs, and more.
 | CHECKPOINT_RESTORE | Allow checkpoint/restore related operations. Introduced in kernel 5.9.
 | DAC_READ_SEARCH | Bypass file read permission checks and directory read and execute permission checks.
 | IPC_LOCK | Lock memory (mlock(2), mlockall(2), mmap(2), shmctl(2)).
 | IPC_OWNER | Bypass permission checks for operations on System V IPC objects.
 | LEASE | Establish leases on arbitrary files (see fcntl(2)).
 | LINUX_IMMUTABLE | Set the FS_APPEND_FL and FS_IMMUTABLE_FL i-node flags.
 | MAC_ADMIN | Allow MAC configuration or state changes. Implemented for the Smack LSM.
 | MAC_OVERRIDE | Override Mandatory Access Control (MAC). Implemented for the Smack Linux Security Module (LSM).
 | NET_ADMIN | Perform various network-related operations.
 | NET_BROADCAST | Make socket broadcasts, and listen to multicasts.
 | PERFMON | Allow system performance and observability privileged operations using perf_events, i915_perf and other kernel subsystems
 | SYS_ADMIN | Perform a range of system administration operations.
 | SYS_BOOT | Use reboot(2) and kexec_load(2), reboot and load a new kernel for later execution.
 | SYS_MODULE | Load and unload kernel modules.
 | SYS_NICE | Raise process nice value (nice(2), setpriority(2)) and change the nice value for arbitrary processes.
 | SYS_PACCT | Use acct(2), switch process accounting on or off.
 | SYS_PTRACE | Trace arbitrary processes using ptrace(2).
 | SYS_RAWIO | Perform I/O port operations (iopl(2) and ioperm(2)).
 | SYS_RESOURCE | Override resource Limits.
 | SYS_TIME | Set system clock (settimeofday(2), stime(2), adjtimex(2)); set real-time (hardware) clock.
 | SYS_TTY_CONFIG | Use vhangup(2); employ various privileged ioctl(2) operations on virtual terminals.
 | SYSLOG | Perform privileged syslog(2) operations.
 | WAKE_ALARM | Trigger something that will wake up the system.
Further reference information is available on the capabilities(7) - Linux man page,
and in the Linux kernel source code.
Both flags support the value ALL, so to allow a container to use all capabilities
except for MKNOD:

$ docker run --cap-add=ALL --cap-drop=MKNOD ...

The --cap-add and --cap-drop flags accept capabilities to be specified with
a CAP_ prefix. The following examples are therefore equivalent:

$ docker run --cap-add=SYS_ADMIN ...
$ docker run --cap-add=CAP_SYS_ADMIN ...

For interacting with the network stack, instead of using --privileged they
should use --cap-add=NET_ADMIN to modify the network interfaces.

$ docker run -it --rm  ubuntu:26.04 ip link add dummy0 type dummy

RTNETLINK answers: Operation not permitted

$ docker run -it --rm --cap-add=NET_ADMIN ubuntu:26.04 ip link add dummy0 type dummy

To mount a FUSE based filesystem, you need to combine both --cap-add and
--device:

$ docker run --rm -it --cap-add SYS_ADMIN sshfs sshfs sven@10.10.10.20:/home/sven /mnt

fuse: failed to open /dev/fuse: Operation not permitted

$ docker run --rm -it --device /dev/fuse sshfs sshfs sven@10.10.10.20:/home/sven /mnt

fusermount: mount failed: Operation not permitted

$ docker run --rm -it --cap-add SYS_ADMIN --device /dev/fuse sshfs

# sshfs sven@10.10.10.20:/home/sven /mnt
The authenticity of host '10.10.10.20 (10.10.10.20)' can't be established.
ECDSA key fingerprint is 25:34:85:75:25:b0:17:46:05:19:04:93:b5:dd:5f:c6.
Are you sure you want to continue connecting (yes/no)? yes
sven@10.10.10.20's password:

root@30aa0cfaf1b5:/# ls -la /mnt/src/docker

total 1516
drwxrwxr-x 1 1000 1000   4096 Dec  4 06:08 .
drwxrwxr-x 1 1000 1000   4096 Dec  4 11:46 ..
-rw-rw-r-- 1 1000 1000     16 Oct  8 00:09 .dockerignore
-rwxrwxr-x 1 1000 1000    464 Oct  8 00:09 .drone.yml
drwxrwxr-x 1 1000 1000   4096 Dec  4 06:11 .git
-rw-rw-r-- 1 1000 1000    461 Dec  4 06:08 .gitignore
....

The default seccomp profile will adjust to the selected capabilities, in order to allow
use of facilities allowed by the capabilities, so you should not have to adjust this.
