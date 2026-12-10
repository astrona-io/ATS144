---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Run Containers In Three User Namespace Modes — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## keep-id without the bind mount

Symptom: `cargo-keep-id` fails with "Container cargo-144 must mount ~/cargo-144 at /data".

The user namespace mode and the mount are both set when the container is created. Remove `cargo-144` with `podman rm cargo-144` and run it again with `--userns=keep-id` and `-v ~/cargo-144:/data:Z`.

## auto without a size

Symptom: `beacon-auto` fails with "Container beacon-144 must get an automatic user namespace of 4096 IDs".

`--userns=auto` alone sizes the block from the image. Recreate `beacon-144` with `--userns=auto:size=4096`.

## auto instead of nomap

Symptom: `probe-nomap` fails with "Container probe-144 must map your whole subordinate range", or `podman run` fails because no free IDs are left.

`auto` gives a part of the range. `nomap` gives the whole range without your UID. Recreate `probe-144` with `--userns=nomap`.

## Plain podman mount

Symptom: `podman mount beacon-144` prints `Error: cannot run command "podman mount" in rootless mode, must execute `podman unshare` first`.

Run `podman unshare podman mount beacon-144`.

## A path from another container

Symptom: `rootfs-path` fails with "~/beacon-144-rootfs.txt must hold the path that podman mount prints for beacon-144".

Every container has its own mount path, and it changes when you recreate the container. Save the path again after the last `podman run` of `beacon-144`.

## No free IDs for the auto container

Symptom: `podman run --userns=auto:size=4096 ...` fails with `Error: creating container storage: not enough unused IDs in user namespace`.

`cargo-144` or `probe-144` already exists. A container made with `keep-id` or `nomap` uses your whole subordinate range, even after it has stopped, so no free block is left. Remove that container, start `beacon-144`, then create the other container again.
