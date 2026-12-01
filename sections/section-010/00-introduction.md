# Rootless Containers

Most container tools started with one design: a background service that runs as root and starts every container for you. That design works, but it means that every container, and every user who can talk to the service, is close to full control of the machine. Podman takes another path. It runs containers as the normal user who starts them, with no root rights at all.

This section explains how that works and where it stops. You see that a rootless container runs as your own user on the host, even when the program inside thinks it is root. You learn how Linux user namespaces map the user IDs inside a container to a range of IDs that belongs to you, and how to fix the file permission errors that this mapping can cause. Last, you meet the limits of rootless containers, such as ports below 1024, and the program that gives them their network connection.

## What you will learn

The section moves from the idea to the details:

- **What Rootless Means.** A rootless container runs as your user on the host. Root inside the container is your own user outside, which keeps the damage small when something goes wrong.
- **User Namespaces.** `/etc/subuid` and `/etc/subgid` give each user a range of IDs. Podman maps container IDs into that range, and `podman unshare` lets you see and change files the way the container sees them.
- **Rootless Limits.** A normal user cannot open ports below 1024 by default. pasta connects rootless containers to the network, and your images live in your home directory.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine with SELinux turned on and Podman installed, where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- show with `podman top` which host user runs each process of a container;
- explain why a rootless container does less damage than a rootful one;
- read `/etc/subuid` and the user ID map of your user namespace;
- fix a permission error on a bind-mounted folder with `podman unshare chown`;
- publish a rootless web server on a port above 1024 and explain why port 80 fails;
- name the network program and the storage folder of rootless Podman.
