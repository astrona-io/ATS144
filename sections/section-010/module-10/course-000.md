# What Rootless Means

Podman runs containers as the normal user who starts them. There is no background service with root rights in between, and no `sudo` in front of the command. This is what "rootless" means, and it changes who a container really is on the host.

This module shows that a rootless container is a set of processes owned by your own user. It explains why the program inside still sees itself as root, and why that inside root has no more power on the host than you have. You then compare the damage a broken rootless container can do with the damage of a rootful one, and learn which jobs still need root on the host.

## What you will learn

After this module, you can:

- explain what rootless means and check that your Podman runs rootless;
- show with `podman top` which host user runs each process of a container;
- explain why root inside a rootless container is your own user outside;
- explain how rootless containers keep the blast radius of a break-out small;
- name jobs that still need a rootful Podman and tell the rootful store from your own.

## How the module is laid out

You start with **Runs As Your User**, which shows where a rootless container runs and who owns its processes. **Container Root Maps To You** then compares the user inside the container with the user on the host, and a graded lab follows right after it. **A Smaller Blast Radius** shows what a process that escapes can and cannot do. **Rootful Or Rootless** closes the module with the jobs that still need root and how to choose between the two modes.

## Before you start

You should know how to run a container with `podman run` and list containers with `podman ps`. It helps to know that Linux gives every user a number, the user ID (UID), and that root is UID 0.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
