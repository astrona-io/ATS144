---
title: Why it works
order: 20
summary: How systemd delegation hands cgroup controllers to a user, and how Podman turns the limit options into cgroup files.
---
# Delegate cgroup Controllers And Limit A Rootless Container — Why It Works

This page explains which component sets each limit and why the CPU pin needed root once.

## Who owns the cgroup tree

On cgroups version 2, the kernel keeps one tree of control groups under `/sys/fs/cgroup`. systemd manages that tree. For each user it starts `user@<uid>.service`, the user's own systemd, and gives it a subtree. Delegation means that systemd lets the user's processes manage that subtree with a chosen set of controllers. `Delegate=` in the unit lists them.

## Why the drop-in

The unit `user@.service` comes with the system. A file in `/etc/systemd/system/user@.service.d/` adds settings to it without changing the packaged unit, and it applies to the user session of every user. `systemctl daemon-reload` makes systemd read the file. systemd then turns on the new controllers for the running session, so no reboot or new login is needed.

## How Podman sets the limits

Rootless Podman asks the systemd of `student` for a scope for each container, inside the delegated subtree. The OCI runtime `crun` then writes the limits to files of that cgroup: `--memory 128m` to `memory.max`, `--pids-limit 64` to `pids.max`, `--cpus 0.5` to `cpu.max` and `--cpuset-cpus 0` to `cpuset.cpus`. The container sees its own cgroup at `/sys/fs/cgroup`, which is why `cat /sys/fs/cgroup/memory.max` inside it prints the limit. Without the `cpuset` controller in the subtree, `crun` has no `cpuset.cpus` file to write and stops with an error.
