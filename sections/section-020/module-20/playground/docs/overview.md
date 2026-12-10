---
learning_objectives:
- Enter the user namespace with podman unshare and choose a --userns mode
---
# Playground Guide: Podman Unshare And User Namespace Modes

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed and the busybox and valkey images are in your store. Keep this shell open while you work through the pages of the module.

## Enter the user namespace

```sh
podman unshare cat /proc/self/uid_map
podman unshare ls -ld ~
podman create --name probe docker.io/library/busybox:1.37.0 true
podman unshare podman mount probe
podman unshare podman unmount probe
podman rm probe
```

## Compare the modes

```sh
podman run --rm docker.io/library/busybox:1.37.0 cat /proc/self/uid_map
podman run --rm --userns=keep-id docker.io/library/busybox:1.37.0 id -u
podman run --rm --userns=auto:size=4096 docker.io/library/busybox:1.37.0 cat /proc/self/uid_map
podman run --rm --userns=nomap docker.io/library/busybox:1.37.0 cat /proc/self/uid_map
```

## Clean up

```sh
podman ps -a
```

## Common pitfalls

> [!WARNING]
> - `podman mount` works for a rootless user only inside `podman unshare`.
> - With `--userns=keep-id`, the command in the container runs as your UID, not as root.
