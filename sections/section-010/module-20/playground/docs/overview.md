---
learning_objectives:
- Read the user namespace map and fix bind-mount ownership
---
# Playground Guide: User Namespaces

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed and the busybox and nginx images are in your store. Keep this shell open while you work through the pages of the module.

## Read the map

```sh
grep student /etc/subuid /etc/subgid
podman unshare cat /proc/self/uid_map
podman unshare id -u
podman run --rm docker.io/library/busybox:1.37.0 cat /proc/self/uid_map
```

Work out the host UID of container UID 101 and compare it with `podman top`:

```sh
podman run -d --name web docker.io/library/nginx:1.30.8-alpine
podman top web user huser
podman rm -f web
```

## Break and fix a bind mount

```sh
mkdir -p ~/demo/data
podman run --name writer --user 1000:1000 -v ~/demo/data:/data:Z \
  docker.io/library/busybox:1.37.0 sh -c 'echo ready > /data/ready.txt'
ls -ldn ~/demo/data
podman unshare ls -ldn ~/demo/data
podman unshare chown 1000:1000 ~/demo/data
podman start -a writer
ls -ln ~/demo/data
```

Try the other fixes on a fresh folder:

```sh
podman rm writer
podman unshare rm -rf ~/demo
mkdir -p ~/demo/data
podman run --rm --user 1000:1000 --userns=keep-id:uid=1000,gid=1000 \
  -v ~/demo/data:/data:Z docker.io/library/busybox:1.37.0 \
  sh -c 'echo ready > /data/ready.txt; id'
ls -ln ~/demo/data
podman run --rm --user 1000:1000 -v ~/demo/data:/data:Z,U \
  docker.io/library/busybox:1.37.0 sh -c 'echo again > /data/again.txt'
ls -ln ~/demo/data
```

## Clean up

```sh
podman unshare rm -rf ~/demo
```

## Common pitfalls

> [!WARNING]
> - A plain `chown` or `rm` fails on files that belong to the spare UIDs. Use `podman unshare`.
> - `chmod 777` hides the error and opens the folder to every user.
