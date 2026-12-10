---
learning_objectives:
- Drop capabilities, use a read-only root and check seccomp and SELinux
---
# Playground Guide: Locking Down A Container

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed and the nginx and busybox images are in your store. Keep this shell open while you work through the pages of the module.

## Capabilities

```sh
podman run --rm docker.io/library/busybox:1.37.0 grep CapEff /proc/self/status
podman run --rm --cap-drop=all docker.io/library/busybox:1.37.0 chown 1 /etc/hostname
```

## Read-only and no new privileges

```sh
podman run --rm --read-only docker.io/library/busybox:1.37.0 touch /probe.txt
podman run --rm --security-opt no-new-privileges docker.io/library/busybox:1.37.0 grep NoNewPrivs /proc/self/status
```

## All layers together

```sh
podman run -d --name bridge -p 8080:80 \
  --cap-drop=all --cap-add=CHOWN,SETGID,SETUID,NET_BIND_SERVICE \
  --read-only --tmpfs /var/cache/nginx \
  --security-opt no-new-privileges \
  docker.io/library/nginx:1.30.8-alpine
podman top bridge capeff label seccomp
curl -s http://localhost:8080 | grep -o '<title>.*</title>'
```

## Clean up

```sh
podman rm -f bridge
```

## Common pitfalls

> [!WARNING]
> - `--cap-add` without `--cap-drop=all` keeps every default capability.
> - `--privileged` turns off seccomp and SELinux separation for the container.
