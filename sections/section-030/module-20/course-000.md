# Rootless Networking

A normal user cannot create network devices on the host, so rootless Podman cannot plug a container into the host network the way a rootful Podman does. It runs a user-space program instead: pasta. pasta gives each container a network interface, answers its DNS queries and forwards its published ports, all as a process of your own user.

This module looks at what pasta does for one container, how to change its options, and how rootless Podman connects containers on a network that you create.

## What you will learn

After this module, you can:

- read the options that Podman passes to pasta for a container;
- explain how a rootless container reaches DNS and the host with pasta;
- change pasta options for one container with `--network pasta:...` and for every container with `pasta_options`;
- explain how the rootless network namespace and `rootlessport` serve containers on a network you create;
- recognise the error for the removed `slirp4netns` network mode.

## How the module is laid out

You start with **pasta For One Container**, which reads the options of a pasta process and changes them. **Networks You Create** then shows the shared network namespace that rootless Podman uses for a network you create, and the program that forwards its ports.

## Before you start

You should know how `-p <host port>:<container port>` publishes a port and how `podman network create` makes a network. You should know that a rootless container has only your rights, so it cannot open ports below 1024 on the host by default.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
