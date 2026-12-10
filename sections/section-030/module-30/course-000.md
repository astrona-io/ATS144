# cgroups v2 Delegation

A container that uses all the memory or all the CPU time of a machine slows down every other program on it. Limits stop that, and the Linux kernel enforces them with control groups. A rootful Podman can set any limit, because root controls every control group. A rootless Podman can set only the limits that systemd allows your user to set.

This module explains how control groups and their controllers work, how systemd delegates controllers to a user, and how to delegate one more so that a rootless container can be pinned to a CPU.

## What you will learn

After this module, you can:

- explain what a control group and a controller are, and check that a machine uses cgroups version 2;
- read which controllers systemd delegates to your user session;
- set memory, process and CPU limits on a rootless container and read them inside it;
- delegate more controllers with a systemd drop-in file for `user@.service`.

## How the module is laid out

You start with **Controllers And Delegation**, which reads the controllers of your user session and sets limits with them. **Delegate More Controllers** then adds a controller with a drop-in file, and a graded lab follows right after it.

## Before you start

You should know how to run a container with `podman run` and `podman exec`. You should be able to edit a file as root with `sudoedit`, because one step changes the configuration of systemd.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user who may use `sudo`. The image `docker.io/library/busybox:1.37.0` is already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
