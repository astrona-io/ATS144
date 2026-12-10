# Summary

A control group, or cgroup, is a folder in `/sys/fs/cgroup` that holds processes and their limits, and a controller is the part of the kernel that enforces one kind of limit. On cgroups version 2, systemd manages one tree of cgroups and gives each user session, `user@<uid>.service`, a subtree. The setting `Delegate=` decides which controllers that subtree may use, and `cgroup.controllers` in the folder of the session lists them. systemd's own unit delegates `pids`, `memory` and `cpu`.

Rootless Podman can set only the limits whose controller is delegated. `--memory`, `--pids-limit` and `--cpus` use `memory`, `pids` and `cpu`, and `crun` writes them to `memory.max`, `pids.max` and `cpu.max` in the container's cgroup, where the container can read them. `--cpuset-cpus` needs `cpuset`, and without it `crun` fails with ``controller `cpuset` is not available``.

An administrator adds controllers for every user with a drop-in file in `/etc/systemd/system/user@.service.d/` that sets `Delegate=` and with `sudo systemctl daemon-reload`. systemd adds the listed controllers to the ones the unit already has and turns them on in the running session.

Key facts to remember:

- `podman info --format '{{.Host.CgroupsVersion}}'` must print `v2` for rootless limits.
- `cgroup.controllers` of `user@<uid>.service` lists what rootless Podman can use.
- Drop-in, `daemon-reload`, then check `cgroup.controllers` again.

<!-- astrona:playground:destroy -->
