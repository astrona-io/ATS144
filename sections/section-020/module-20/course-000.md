# Podman Unshare And User Namespace Modes

Rootless Podman builds one user namespace for your user and starts every container inside it. Most of the time you never see that namespace. Some jobs need you to step into it, such as reading the files of a container's root filesystem from the host. Other jobs need a container with a different map, for example one that sees your own UID or one that shares no IDs with your other containers.

This module shows how to work inside your user namespace with `podman unshare`, and how the `--userns` option of `podman run` changes the map of one container.

## What you will learn

After this module, you can:

- run commands and scripts inside your rootless user namespace with `podman unshare`;
- mount the root filesystem of a rootless container with `podman unshare podman mount`;
- run a container with `--userns=keep-id`, `--userns=auto` or `--userns=nomap`;
- read the map of a container with `podman inspect` and `/proc/self/uid_map`.

## How the module is laid out

You start with **Podman Unshare**, which steps into the user namespace and mounts the files of a container. **User Namespace Modes** then compares the `--userns` modes, and a graded lab follows right after it.

## Before you start

You should know that `/etc/subuid` gives your user a range of spare UIDs, and that rootless Podman maps container root to your own UID and the other container UIDs into that range. For `student`, the UID is 1001 and the range starts at 589824 with 65536 IDs.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/busybox:1.37.0` and `docker.io/valkey/valkey:9.2.1-alpine` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
