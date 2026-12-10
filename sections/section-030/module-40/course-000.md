# Locking Down A Container

A rootless container already runs with your rights and not with root's. Podman adds more layers by default: a short list of capabilities, a seccomp filter and an SELinux label. You can make each layer tighter for one container, so that a program that is broken into can do even less. This module shows each layer, how to read it and how to tighten it, with nginx as the example.

## What you will learn

After this module, you can:

- read the capabilities of a container and drop every one it does not need with `--cap-drop` and `--cap-add`;
- run a container with a read-only root filesystem and a `tmpfs` where it must write;
- turn on `no-new-privileges` and read the flag inside the container;
- check the seccomp filter and the SELinux label of a container, and explain what `--privileged` and `label=disable` turn off.

## How the module is laid out

You start with **Capabilities**, which reads the default list and cuts it down for nginx. **Read-Only And No New Privileges** then stops the container from changing its own files and from gaining rights. **Seccomp And SELinux** closes the module with the two layers that Podman sets on every container, and a graded lab follows right after it.

## Before you start

You should know how to run a container with `podman run -d -p`, read its output with `podman logs` and remove it with `podman rm -f`. You should know that a rootless container has only your rights on the host.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
