---
title: Why it works
order: 20
summary: Why the folder was closed to container UID 1000, and how podman unshare chown and keep-id open it.
---
# Fix A Permission Error On A Bind-Mounted Folder — Why It Works

This page explains why the container could not write and why the fix gives exactly the right user access.

## Two views of one owner

The folder belongs to `student` on the host. Through the user namespace map, `student` is UID 0 in the container. The container runs as UID 1000, which maps to a spare UID of `student` on the host. With the mode `755` only the owner may write, so UID 1000 gets `Permission denied`. SELinux is not the problem: `:Z` already gave the folder the container's label.

## What podman unshare chown does

`podman unshare` runs `chown` in the same user namespace as your containers. In there you are root, so you may give the folder to any UID of the map. `chown 1000:1000` in the namespace sets the host owner to the spare UID that container UID 1000 maps to. Now the container user is the owner, and the mode `755` lets it write.

## Why podman start is enough

`podman start` runs a stopped container again with the same settings and the same command. The container keeps its name, image, user and mount, so every setting the first check needs stays the same, and the exit code becomes 0.

## The other fix

`--userns=keep-id:uid=1000,gid=1000` maps your own UID to UID 1000 in the container. Then the container user is `student`, who already owns the folder. The user namespace mode is set when a container is created, so this fix needs `podman rm cargo-144` and a new `podman run` with the same name, image, user, mount and command. The volume option `U` (`-v ~/cargo-144/data:/data:Z,U`) also works: Podman changes the owner at start.
