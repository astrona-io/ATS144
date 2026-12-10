---
title: Why it works
order: 20
summary: Why host port 80 fails for a rootless container, and why host port 8080 to container port 80 works.
---
# Publish A Rootless Web Server On Port 8080 — Why It Works

This page explains why the first container could not start and why the new one can.

## Who opens the host port

A rootless container has no root process on the host. For each published port, pasta, a process of `student`, opens a normal listening socket on the host. The kernel lets a normal user open only ports from `net.ipv4.ip_unprivileged_port_start` upward, 1024 by default. Port 80 is below it, so pasta gets `Permission denied` and Podman cannot start the container.

## Why the container port can stay 80

nginx listens on port 80 inside the container's own network namespace, where it is root. The kernel limit applies there too, but root of the namespace may open it. Only the host side of `-p 8080:80` meets the host's limit, and 8080 is above it.

## Why remove and create again

The port mappings are part of the container's configuration, written when Podman creates it. `podman start` uses the same configuration again, so `beacon-144` must be removed and created again with the new `-p`.

## Why not lower the limit

`sudo sysctl net.ipv4.ip_unprivileged_port_start=80` would let port 80 work, but it needs root and opens the low ports to every user of the machine. The task keeps the host unchanged, and the check reads the setting to make sure it is still 1024.
