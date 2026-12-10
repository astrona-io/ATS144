---
title: Terminal walkthrough
order: 10
summary: Replace the privileged bridge-144 with one that drops every capability but four, uses a read-only root filesystem with a tmpfs for the nginx cache, and sets no-new-privileges.
---
# Lock Down A Rootless Web Server — Solution

You solve this lab by replacing `bridge-144` with a container that has the security options of the task. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

```sh
podman inspect bridge-144 --format '{{.HostConfig.Privileged}} {{.HostConfig.SecurityOpt}}'
podman inspect bridge-144 --format '{{len .EffectiveCaps}} capabilities'
```

The container is privileged, has SELinux separation turned off and holds every capability. Every check fails at this point, because each one first checks that `bridge-144` is not privileged.

## Step 2: replace bridge-144 (checks `capabilities`, `read-only`, `security-options` and `serves-http`)

The security options are set when a container is created, so remove the old container and create a new one with the same name, image and port:

```sh
podman rm -f bridge-144
podman run -d --name bridge-144 \
  --cap-drop=all --cap-add=CHOWN,SETGID,SETUID,NET_BIND_SERVICE \
  --read-only --tmpfs /var/cache/nginx \
  --security-opt no-new-privileges \
  -p 8144:80 docker.io/library/nginx:1.30.8-alpine
```

`--tmpfs /var/cache/nginx` gives nginx one writable folder for its cache. The other folders nginx writes to, such as `/run` and `/tmp`, are already writable, because `--read-only` mounts a tmpfs on them by default.

## Step 3: check the result

```sh
podman inspect bridge-144 --format '{{.EffectiveCaps}}'
podman inspect bridge-144 --format '{{.HostConfig.ReadonlyRootfs}} {{.HostConfig.SecurityOpt}}'
podman inspect bridge-144 --format '{{.ProcessLabel}}' | cut -d: -f1-3
podman exec bridge-144 grep -E 'NoNewPrivs|Seccomp:' /proc/1/status
curl -s http://localhost:8144 | grep -o '<title>.*</title>'
```

```text
[CAP_CHOWN CAP_NET_BIND_SERVICE CAP_SETGID CAP_SETUID]
true [no-new-privileges]
system_u:system_r:container_t
NoNewPrivs:	1
Seccomp:	2
<title>Welcome to nginx!</title>
```

`cut` keeps the user, role and type of the SELinux label and leaves out the level `s0` and the two random categories at its end. `Seccomp: 2` means that a seccomp filter is active. The checks `capabilities`, `read-only`, `security-options` and `serves-http` pass.

## Step 4: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
