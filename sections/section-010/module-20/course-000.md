# User Namespaces

The previous module showed that container root is your own user on the host, and that every other container user maps to a spare UID. This module opens that map. You learn where the spare UIDs come from, how to read the map of your own user namespace, and how to step into it with `podman unshare`.

The map matters most when a container writes to a folder of the host. A file that the container's user creates belongs to a spare UID on the host, and a folder that you own may be closed to the container's user. This module shows why, and how to fix it.

## What you will learn

After this module, you can:

- read the ranges in `/etc/subuid` and `/etc/subgid` and explain what they give a user;
- read the UID map of your user namespace and work out which host UID a container UID maps to;
- use `podman unshare` to see and change files the way the container sees them;
- fix a permission error on a bind-mounted folder with `podman unshare chown` or `--userns=keep-id`.

## How the module is laid out

You start with **Subordinate IDs**, which reads `/etc/subuid` and `/etc/subgid` and the map they produce. **Volume File Ownership** then shows a permission error on a bind-mounted folder and three ways to fix it, and a graded lab follows right after it.

## Before you start

You should know what the module **What Rootless Means** taught: container root maps to your user and the other container users map to spare UIDs. You should know how `-v <host folder>:<container folder>` mounts a folder into a container, and how `ls -l` shows the owner of a file.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/busybox:1.37.0` and `docker.io/library/nginx:1.30.8-alpine` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
