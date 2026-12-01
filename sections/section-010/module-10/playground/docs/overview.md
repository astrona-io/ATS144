---
learning_objectives:
- Compare the container user and the host user of a rootless container
---
# Playground Guide: What Rootless Means

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed and the nginx and busybox images are in your store. Keep this shell open while you work through the pages of the module.

## Check that you are rootless

```sh
podman info --format '{{.Host.Security.Rootless}}'
podman info --format '{{.Store.GraphRoot}}'
```

## Compare the two users

```sh
podman run -d --name web docker.io/library/nginx:1.30.8-alpine
podman top web user huser args
id -u
id -nu <the HUSER of the root line>
pid=$(podman inspect web --format '{{.State.Pid}}')
ps -o user,pid,comm -p "$pid"
podman run --rm docker.io/library/busybox:1.37.0 id
```

## Try to reach a host secret

```sh
podman run --rm --security-opt label=disable -v /etc:/host-etc:ro \
  docker.io/library/busybox:1.37.0 cat /host-etc/shadow
podman run --rm --security-opt label=disable -v /etc:/host-etc:ro \
  docker.io/library/busybox:1.37.0 ls -ln /host-etc/shadow
```

## Clean up

```sh
podman rm -f web
```

## Common pitfalls

> [!WARNING]
> - `sudo podman` works on root's store; stay as `student`.
> - `podman top` without `huser` shows only the users inside the container.
