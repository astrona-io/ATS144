# Controllers And Delegation

The Linux kernel limits groups of processes with control groups, or cgroups. A cgroup is a folder in `/sys/fs/cgroup` that holds a set of processes and the limits that apply to them. A controller is the part of the kernel that enforces one kind of limit: `memory` for memory, `cpu` for CPU time, `cpuset` for which CPUs, `io` for disk access and `pids` for the number of processes. This part shows which controllers a rootless container can use, and why.

## Check the cgroup version

Fedora uses cgroups version 2, where all controllers share one tree of cgroups. Rootless limits work only on version 2. `podman info` prints the version, the program that manages the cgroups and the controllers that your Podman can use:

```sh
podman info --format '{{.Host.CgroupsVersion}} {{.Host.CgroupManager}}'
podman info --format '{{.Host.CgroupControllers}}'
```

The first line prints `v2 systemd`. systemd manages the tree, and Podman asks systemd for a cgroup for each container. The second line lists the controllers that your user may use.

## Delegation: what systemd hands to your user

systemd starts one service for each logged-in user, `user@<uid>.service`, the systemd of that user. It gives that service a subtree of cgroups, and delegation means that it lets the user's processes manage that subtree with a chosen list of controllers. The list comes from the setting `Delegate=` of the unit. Read the controllers of your user session:

```sh
cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers
```

The unit `user@.service` that comes with systemd sets `Delegate=pids memory cpu`, so the list holds `cpu`, `memory` and `pids`. Some systems add `io` with a drop-in file. `cpuset` is missing. Podman cannot use a controller that is not in this list.

![Diagram: systemd owns the cgroup tree and delegates cpu, memory and pids to user@1001.service; the container's cgroup inside it can use only those controllers](images/cgroup-delegation.svg)

## Set limits with the delegated controllers

`podman run` has one option for each common limit. `--memory` sets the most memory the container may use, `--pids-limit` the most processes, and `--cpus` how many CPUs worth of time it may use. Start a container with all three and read the limits inside it:

```sh
podman run -d --name probe --memory 128m --pids-limit 64 --cpus 0.5 \
  docker.io/library/busybox:1.37.0 sleep infinity
podman exec probe cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/pids.max /sys/fs/cgroup/cpu.max
```

```text
134217728
64
50000 100000
```

The container sees its own cgroup at `/sys/fs/cgroup`. `memory.max` holds 128 MiB in bytes. `cpu.max` means 50000 microseconds of CPU time in each period of 100000, which is half a CPU. The OCI runtime `crun` wrote these files when it created the container. `podman inspect` shows the same values in the container's configuration:

```sh
podman inspect probe --format '{{.HostConfig.Memory}} {{.HostConfig.PidsLimit}} {{.HostConfig.NanoCpus}}'
podman rm -f probe
```

```text
134217728 64 500000000
```

You now know which controllers your user has and how to use them. The next question is what happens when a limit needs a controller that systemd did not delegate.

## Common pitfalls

> [!WARNING]
> - On a machine with cgroups version 1, rootless Podman cannot set `--memory`, `--cpus` or `--cpuset-cpus`. Check the version with `podman info` first.
> - `--cpus 0.5` is half of one CPU, not half of all CPUs.
> - The limits apply to the whole container, not to each process in it.
