---
title: Why it works
order: 20
summary: How the user namespace gives each container process two users, and how podman top shows both.
---
# Compare The Container User And The Host User — Why It Works

This page explains where the two columns come from and why container root is `student`.

## One process, two users

Rootless Podman starts every container in a user namespace. The kernel keeps a map for that namespace: UID 0 inside maps to the UID of `student` outside, and UID 1 and higher inside map to the spare range that `/etc/subuid` gives `student`. A process has one real UID on the host, and the kernel shows it through the map to everything inside the namespace.

## What podman top reads

`podman top` lists the processes of the container. For each process, the descriptor `user` prints the user as the container sees it, through the map and the container's own `/etc/passwd`. The descriptor `huser` prints the UID on the host, without the map. The nginx master process starts as root, so its `HUSER` is the UID of `student`. The workers switch to the image's user `nginx`, UID 101, which maps into the spare range.

## Why id -nu

`HUSER` shows a number, because the lookup happens inside the container's namespace. `id -nu <uid>` asks the host's account database for the name of that UID. The spare UIDs have no name; only your own UID does.

## How the checks compare

The grader runs `podman top bridge-144 user huser` again and compares the pairs of `USER` and `HUSER` with your file. The order of the lines and the spaces between the columns do not matter. It takes the `HUSER` of the `root` line and turns it into an account name, the same way `id -nu` does.
