---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Delegate cgroup Controllers And Limit A Rootless Container — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## No daemon-reload

Symptom: `delegation` fails with "The user session of student has no cpuset controller; reload systemd".

systemd reads unit files only when it starts or reloads. Run `sudo systemctl daemon-reload`.

## A drop-in in the wrong folder

Symptom: `delegation` fails with "No drop-in for user@.service in /etc/systemd/system delegates cpuset and io".

The folder name must be `user@.service.d`, with the `@`, and the file name must end in `.conf`. A file in `~/.config/systemd/user/` changes units of the user session, not the unit that starts it.

## Starting the container before the delegation

Symptom: `podman run` fails with `controller `cpuset` is not available`, and `probe-144` stays in the state `Created`.

Remove it with `podman rm probe-144` and run it again after the delegation step.

## Limits in the wrong unit

Symptom: `probe-limits` fails with a message about the memory or the CPUs.

`--memory 128m` means 128 MiB. `--cpus 0.5` means half a CPU, and `--cpuset-cpus 0` means only the CPU number 0. Recreate `probe-144` with the exact values.

## A memory value typed by hand

Symptom: `memory-file` fails.

Write the file from the container, with `podman exec probe-144 cat /sys/fs/cgroup/memory.max > ~/probe-144-memory.txt`, so it holds exactly what the container reads.
