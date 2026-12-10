# Read-Only And No New Privileges

A program that is broken into often tries to change files of the container, for example to replace a program or to add one. It may also run a program that gains more rights when it starts. Two options of `podman run` close both paths: `--read-only` and `--security-opt no-new-privileges`. This part shows each one and how nginx keeps working with them.

## A read-only root filesystem

The root filesystem of a container is the image plus a writable layer for the container's changes. `--read-only` mounts it without that write access:

```sh
podman run --rm --read-only docker.io/library/busybox:1.37.0 touch /probe.txt
```

```text
touch: /probe.txt: Read-only file system
```

Many programs still need a few folders to write to. Podman therefore mounts a `tmpfs`, a small filesystem in memory, on `/dev`, `/dev/shm`, `/run`, `/tmp` and `/var/tmp` when the root filesystem is read-only. Writing there works:

```sh
podman run --rm --read-only docker.io/library/busybox:1.37.0 sh -c 'touch /tmp/probe.txt && echo written'
```

```text
written
```

`--read-only-tmpfs=false` turns off those `tmpfs` mounts, and then even `/tmp` is read-only.

## nginx with a read-only root

nginx writes its cache to `/var/cache/nginx`, which is not one of the default `tmpfs` folders. Start it read-only and read its log:

```sh
podman run -d --name bridge --read-only -p 8081:80 docker.io/library/nginx:1.30.8-alpine
podman logs bridge
podman rm -f bridge
```

The log ends with `mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)`. `--tmpfs <folder>` mounts one more `tmpfs` where the program must write. Give nginx its cache folder:

```sh
podman run -d --name bridge --read-only --tmpfs /var/cache/nginx -p 8081:80 docker.io/library/nginx:1.30.8-alpine
podman inspect bridge --format '{{.HostConfig.ReadonlyRootfs}}'
curl -s http://localhost:8081 | grep -o '<title>.*</title>'
```

```text
true
<title>Welcome to nginx!</title>
```

The files in a `tmpfs` are gone when the container stops. Keep data that must last in a volume instead.

## No new privileges

Some programs gain rights when they start, through the set-user-ID bit or file capabilities. A process that is broken into could run such a program to get more power. `--security-opt no-new-privileges` sets a flag on the container's first process, and the kernel then refuses to give more rights to any program it starts. Read the flag in a container with and without the option:

```sh
podman run --rm docker.io/library/busybox:1.37.0 grep NoNewPrivs /proc/self/status
podman run --rm --security-opt no-new-privileges docker.io/library/busybox:1.37.0 grep NoNewPrivs /proc/self/status
```

```text
NoNewPrivs:	0
NoNewPrivs:	1
```

The kernel keeps the flag for every child process, so no program in the container can turn it off. To set it for every container of your user, add `no_new_privileges = true` to the `[containers]` table of `~/.config/containers/containers.conf`.

![Diagram: a locked-down nginx container with four capabilities, a read-only root filesystem with tmpfs on /var/cache/nginx, /run and /tmp, and NoNewPrivs set](images/locked-container.svg)

Remove the container when you are done:

```sh
podman rm -f bridge
```

You now know how to stop a container from changing its files and from gaining rights. Two more layers, seccomp and SELinux, are already on by default.

## Common pitfalls

> [!WARNING]
> - A program that fails with `Read-only file system` names the folder in its log. Add a `--tmpfs` for that folder, not `--read-only=false`.
> - Files in a `tmpfs` are lost when the container stops. Use a volume for data.
> - `no-new-privileges` does not remove rights the process already has. Combine it with `--cap-drop`.
