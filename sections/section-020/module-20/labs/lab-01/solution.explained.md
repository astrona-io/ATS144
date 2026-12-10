---
title: Why it works
order: 20
summary: What keep-id, auto and nomap write into the UID map, and why podman mount needs podman unshare.
---
# Run Containers In Three User Namespace Modes — Why It Works

This page explains what each user namespace mode does to the UID map and why the mount path needs `podman unshare`.

## Two maps, one after the other

Rootless Podman first creates the user namespace of `student`. In there, ID 0 is `student` and IDs 1 to 65536 are the subordinate range from `/etc/subuid`. Each container then gets its own map into that namespace. The `UidMap` list in `{{json .HostConfig.IDMappings}}` shows this second map as `<container ID>:<namespace ID>:<count>`. A middle value of `0` means that your own UID is part of the map.

## keep-id

`--userns=keep-id` puts your UID at the same number inside the container and makes it the default user. So `id -u` prints `1001`, and the file it writes belongs to `student` on the host. Podman fills the IDs around it with subordinate IDs, which gives a map such as `0:1:1001`, `1001:0:1` and `1002:1002:64535`.

## auto

`--userns=auto` gives the container a block of subordinate IDs that no other `auto` container uses. `size=4096` sets the size of the block. Without it, Podman sizes the block from the users of the image. Your own UID is not in the block, so a process that escapes cannot act as `student`.

## nomap

`--userns=nomap` maps the whole subordinate range and leaves out your own UID. Container root is then a subordinate ID too. The mode works only for rootless containers.

## Why podman mount needs podman unshare

The files of a container's root folder belong to IDs of your namespace. Mounting it needs the rights of root in that namespace, so rootless `podman mount` refuses to run alone. `podman unshare` runs the command as root of your namespace, where the mount works. The mount path stays valid only inside that namespace; from your normal shell, use `podman unshare ls <path>` to read it.
