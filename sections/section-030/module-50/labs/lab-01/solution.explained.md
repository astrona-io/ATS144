---
title: Why it works
order: 20
summary: Why a missing subordinate range gives a single-UID namespace that survives the fix, and why a root container can block a rootless port.
---
# Troubleshoot Two Broken Rootless Set-Ups — Why It Works

This page explains the cause of each error and why each fix works.

## A user without subordinate IDs

Rootless Podman builds its user namespace with `newuidmap` and `newgidmap`, which read the ranges in `/etc/subuid` and `/etc/subgid`. A user with no line gets a namespace that maps only the user's own UID. Podman warns about it, and any image whose files belong to other users fails to unpack, because those UIDs do not exist in the namespace.

## Why the fix needs podman system migrate

Rootless Podman keeps a small pause process that holds its user namespace open, so that every later Podman command joins the same namespace. That namespace was created before the range existed. `usermod` changes the files, but not a namespace that is already running. `podman system migrate` stops the pause process and updates the containers, and the next command builds a new namespace from the new range.

## A root container on the same port

A rootless container publishes a port through pasta, a process of your user that opens a normal listening socket on the host. A socket can be opened only once, and the root container `bridge-144` held port 8144 on the host network. Root's containers live in root's own store, so `podman ps` as `student` does not show them; `sudo podman ps` does. The name was the same by chance, but the two containers have nothing else in common. Once root's container was gone, `podman start` reused the settings that the container of `student` already had.
