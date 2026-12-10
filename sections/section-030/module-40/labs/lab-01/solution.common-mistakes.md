---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Lock Down A Rootless Web Server — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## --cap-drop=all without the four capabilities

Symptom: `bridge-144` exits, and `podman logs bridge-144` shows `chown("/var/cache/nginx/client_temp", 101) failed (1: Operation not permitted)` or `bind() to 0.0.0.0:80 failed (13: Permission denied)`.

nginx needs `CHOWN`, `SETGID`, `SETUID` and `NET_BIND_SERVICE`. Add all four with `--cap-add`.

## --read-only without a tmpfs for the cache

Symptom: `bridge-144` exits, and `podman logs bridge-144` shows `mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)`.

Add `--tmpfs /var/cache/nginx`.

## Keeping --privileged or label=disable

Symptom: every check fails with "Container bridge-144 must not be privileged", or `security-options` fails with "Container bridge-144 must keep SELinux separation".

Leave out `--privileged` and every `--security-opt label=...` and `seccomp=...` option.

## A new name or port

Symptom: every check fails with "student has no container named bridge-144", or `serves-http` fails with a message about the port.

Keep the name `bridge-144` and `-p 8144:80`. `podman rm -f bridge-144` frees the name and the port.
