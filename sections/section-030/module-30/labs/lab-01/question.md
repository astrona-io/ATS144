# Delegate cgroup Controllers And Limit A Rootless Container

You start as `student` on a Fedora 45 machine with Podman installed and `docker.io/library/busybox:1.37.0` in your store. systemd gives the user session of `student` only its default cgroup controllers, and a rootless container cannot be pinned to a CPU yet.

1. A drop-in file for `user@.service` in `/etc/systemd/system/user@.service.d/` delegates the controllers `cpu`, `cpuset`, `io`, `memory` and `pids`, and the user session of `student` has all five.
2. The container `probe-144` runs `busybox` with the command `sleep infinity`, a memory limit of 128 MiB, a limit of 64 processes, half a CPU and CPU 0 only.
3. `~/probe-144-memory.txt` holds the content of `/sys/fs/cgroup/memory.max` as `probe-144` reads it, and nothing else.

Use `sudo` only for the systemd configuration. Run the container as `student` and do not reboot the machine.
