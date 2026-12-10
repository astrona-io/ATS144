---
title: Terminal walkthrough
order: 10
summary: Run one container each with --userns=keep-id, --userns=auto:size=4096 and --userns=nomap, then read the mount path of beacon-144 with podman unshare podman mount.
---
# Run Containers In Three User Namespace Modes — Solution

You solve this lab with `podman run --userns` and `podman unshare podman mount`. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Check your UID, your subordinate range and the empty folder:

```sh
id -u
grep student /etc/subuid
ls -la ~/cargo-144
podman ps -a
```

No container exists yet, so every check fails at this point.

## Step 2: run beacon-144 in an automatic user namespace (check `beacon-auto`)

Start the `auto` container first. `--userns=auto:size=4096` asks Podman for a block of 4096 IDs from your subordinate range that no other container's own map uses. A container made with `keep-id` or `nomap`, even a stopped one, uses the whole range, and `auto` then fails with `not enough unused IDs in user namespace`:

```sh
podman run -d --name beacon-144 --userns=auto:size=4096 \
  docker.io/valkey/valkey:9.2.1-alpine
podman inspect beacon-144 --format '{{json .HostConfig.IDMappings}}'
```

```text
{"UidMap":["0:1:4096"],"GidMap":["0:1:4096"]}
```

Container UID 0 maps to ID 1 of your namespace, which is the first subordinate UID, not your own UID. The check `beacon-auto` passes.

## Step 3: run cargo-144 with keep-id (check `cargo-keep-id`)

`--userns=keep-id` maps your own UID to the same UID in the container and runs the command as that user:

```sh
podman run --name cargo-144 --userns=keep-id \
  -v ~/cargo-144:/data:Z docker.io/library/busybox:1.37.0 \
  sh -c 'id -u > /data/id.txt'
cat ~/cargo-144/id.txt
ls -ln ~/cargo-144/id.txt
```

The file holds your UID, `1001` for `student`, and `ls -ln` shows that UID as the owner. The container user and the host user are the same. The check `cargo-keep-id` passes.

## Step 4: run probe-144 with nomap (check `probe-nomap`)

`--userns=nomap` maps the whole subordinate range, but not your own UID:

```sh
podman run -d --name probe-144 --userns=nomap \
  docker.io/library/busybox:1.37.0 sleep infinity
podman inspect probe-144 --format '{{json .HostConfig.IDMappings}}'
```

With a range of 65536 IDs, `UidMap` is `["0:1:65536"]`. The check `probe-nomap` passes.

## Step 5: save the mount path of beacon-144 (check `rootfs-path`)

A normal user cannot run `podman mount`. Run it inside the rootless user namespace with `podman unshare`, and save the path it prints:

```sh
podman unshare podman mount beacon-144 > ~/beacon-144-rootfs.txt
cat ~/beacon-144-rootfs.txt
```

The file holds one path that ends in `/merged`, under `~/.local/share/containers/storage/overlay/`. The check `rootfs-path` passes.

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
