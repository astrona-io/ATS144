---
title: Terminal walkthrough
order: 10
summary: Delegate cpu, cpuset, io, memory and pids to user sessions with a systemd drop-in, then run probe-144 with --memory, --pids-limit, --cpus and --cpuset-cpus.
---
# Delegate cgroup Controllers And Limit A Rootless Container — Solution

You solve this lab with a systemd drop-in file and `podman run` with limit options. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Read the controllers of your user session and try a CPU pin:

```sh
cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers
podman run --rm --cpuset-cpus 0 docker.io/library/busybox:1.37.0 true
```

The list has no `cpuset`, and `podman run` fails with `controller `cpuset` is not available`. Every check fails at this point.

## Step 2: delegate the controllers (check `delegation`)

Writing a systemd unit needs root, so this step uses `sudo`. Create the drop-in folder:

```sh
sudo mkdir -p /etc/systemd/system/user@.service.d
```

Save this as `/etc/systemd/system/user@.service.d/delegate.conf` (for example with `sudoedit`):

```ini
[Service]
Delegate=cpu cpuset io memory pids
```

Load it:

```sh
sudo systemctl daemon-reload
```

Then check the result:

```sh
cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers
```

```text
cpuset cpu io memory pids
```

The check `delegation` passes.

## Step 3: run probe-144 with its limits (check `probe-limits`)

```sh
podman run -d --name probe-144 --memory 128m --pids-limit 64 \
  --cpus 0.5 --cpuset-cpus 0 docker.io/library/busybox:1.37.0 sleep infinity
podman inspect probe-144 --format '{{.HostConfig.Memory}} {{.HostConfig.PidsLimit}} {{.HostConfig.NanoCpus}} {{.HostConfig.CpusetCpus}}'
```

```text
134217728 64 500000000 0
```

128 MiB is 134217728 bytes, and half a CPU is 500000000 nano CPUs. The check `probe-limits` passes.

## Step 4: save the memory limit the container reads (check `memory-file`)

```sh
podman exec probe-144 cat /sys/fs/cgroup/memory.max > ~/probe-144-memory.txt
cat ~/probe-144-memory.txt
```

```text
134217728
```

The check `memory-file` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
