# User Namespaces

A rootless container needs more than one user ID. The program inside often runs as root, and many images also have files that belong to other users, such as `nginx` or `postgres`. Linux user namespaces make that possible: they map each user ID inside the container to a user ID on the host that belongs to you.

This section shows where those IDs come from and how to work with them. You read the ranges in `/etc/subuid` and `/etc/subgid`, see the map that Podman builds from them, and fix the file permission errors that the map can cause on a bind mount. You then use `podman unshare` to work inside your user namespace, and the `--userns` option to choose a different map for one container.

## What you will learn

The section moves from the ranges to the choices you have:

- **Subordinate IDs.** `/etc/subuid` and `/etc/subgid` give each user a range of spare IDs, and Podman maps container IDs into that range.
- **Volume File Ownership.** Files that a container writes to a bind mount belong to a mapped ID, and `podman unshare chown` fixes their owner.
- **Podman Unshare.** `podman unshare` runs a command inside your user namespace, for example to mount a container's root filesystem.
- **User Namespace Modes.** `--userns=keep-id`, `--userns=auto` and `--userns=nomap` change how one container's IDs map to the host.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine with SELinux turned on and Podman installed, where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- read `/etc/subuid` and the user ID map of your user namespace;
- fix a permission error on a bind-mounted folder with `podman unshare chown`;
- mount the root filesystem of a rootless container with `podman unshare`;
- run a container with `--userns=keep-id`, `--userns=auto` or `--userns=nomap` and read its map.
