---
title: Why it works
order: 20
summary: Which capability each part of nginx needs, why the root filesystem can be read-only, and which component enforces each option.
---
# Lock Down A Rootless Web Server — Why It Works

This page explains why nginx needs exactly these four capabilities and which part of the system enforces each option.

## The four capabilities

The nginx master process starts as container root. It binds port 80, which is below 1024 inside the container's network namespace, so it needs `NET_BIND_SERVICE`. It creates its cache folders and gives them to the `nginx` user, which needs `CHOWN`. It then starts its worker processes as the `nginx` user, which needs `SETGID` and `SETUID`. `--cap-drop=all` removes every other capability, and `--cap-add` puts these four back. The kernel checks the capabilities of each process when it makes a system call.

## A read-only root filesystem

`--read-only` mounts the image layers of the container without write access. A process that is broken into cannot change the programs or the configuration of the container. nginx still needs to write its cache, so `--tmpfs /var/cache/nginx` mounts a small folder in memory there. Podman also mounts a tmpfs on `/run`, `/tmp`, `/var/tmp`, `/dev` and `/dev/shm` by default when the root filesystem is read-only.

## no-new-privileges, seccomp and SELinux

`no-new-privileges` sets a flag on the container's first process. The kernel then refuses to give more rights to any program that the process starts, even a set-user-ID program. The seccomp filter is a list of system calls that Podman passes to `crun`, and the kernel blocks the calls that are not on it. SELinux labels the container process with the type `container_t` and two random categories, so it can only touch files with the same label. The starting container turned the label off with `label=disable` and turned off the other protections with `--privileged`; the new container uses the defaults again.
