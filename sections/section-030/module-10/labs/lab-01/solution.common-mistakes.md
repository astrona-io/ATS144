---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Publish A Rootless Web Server On Port 8080 — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Starting the old container again

Symptom: `podman start beacon-144` fails with `Listen failed for HOST TCP port */80`.

The old container still publishes port 80. Remove it with `podman rm -f beacon-144` and run it again with `-p 8080:80`.

## Swapping the two numbers

Symptom: `beacon-published` fails with "must publish port 80 on host port 8080 only", and `curl` gets no answer.

`-p 80:8080` asks for host port 80 and container port 8080. The host port comes first: `-p 8080:80`.

## Using sudo

Symptom: `beacon-published` fails with "Root's container store has a container named beacon-144".

`sudo podman run -p 80:80` works, but it is a rootful container. Remove it with `sudo podman rm -f beacon-144` and run the container as yourself.

## Lowering the port limit

Symptom: `beacon-published` fails with "net.ipv4.ip_unprivileged_port_start must stay 1024".

Set it back with `sudo sysctl net.ipv4.ip_unprivileged_port_start=1024` and remove any file you added in `/etc/sysctl.d/`.

## Saving the whole sysctl line

Symptom: `port-limit-recorded` fails and the file holds `net.ipv4.ip_unprivileged_port_start = 1024`.

Use `sysctl -n`, which prints the value alone.
