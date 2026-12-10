# Capabilities

Linux splits the power of root into about forty capabilities. A capability is one right that the kernel checks when a process asks for it, such as changing the owner of a file (`CHOWN`) or opening a port below 1024 (`NET_BIND_SERVICE`). A process in a container has only the capabilities that Podman gives it, even when it runs as root inside. This part shows the default list and how to cut it down to what one program needs.

## Read the default list

Start a container and ask Podman which capabilities its process holds:

```sh
podman run -d --name probe docker.io/library/busybox:1.37.0 sleep infinity
podman inspect probe --format '{{.EffectiveCaps}}'
```

```text
[CAP_CHOWN CAP_DAC_OVERRIDE CAP_FOWNER CAP_FSETID CAP_KILL CAP_NET_BIND_SERVICE CAP_SETFCAP CAP_SETGID CAP_SETPCAP CAP_SETUID CAP_SYS_CHROOT]
```

These eleven are the defaults of Podman. Root inside the container may change file owners, send signals and switch users, but it may not, for example, load kernel modules or change the system time. In a rootless container, each capability works only inside your user namespace, so `CHOWN` can give a file only to a UID of your own range. Remove the container:

```sh
podman rm -f probe
```

## Drop everything

`--cap-drop=all` removes every capability. Even root inside the container then cannot do what a capability allows:

```sh
podman run --rm --cap-drop=all docker.io/library/busybox:1.37.0 chown 1 /etc/hostname
```

```text
chown: /etc/hostname: Operation not permitted
```

The kernel refused the call, because the process lacks `CHOWN`. Most programs need a few capabilities. nginx shows which ones, one at a time:

```sh
podman run -d --name bridge --cap-drop=all -p 8080:80 docker.io/library/nginx:1.30.8-alpine
podman logs bridge
podman rm -f bridge
```

The log ends with `chown("/var/cache/nginx/client_temp", 101) failed (1: Operation not permitted)`. The nginx master process starts as root, creates its cache folders and gives them to the `nginx` user, UID 101.

## Add back only what is needed

`--cap-add` gives back single capabilities after `--cap-drop=all`. nginx needs four: `CHOWN` for its cache folders, `SETGID` and `SETUID` to start its worker processes as the `nginx` user, and `NET_BIND_SERVICE` to listen on port 80 inside the container:

```sh
podman run -d --name bridge -p 8080:80 \
  --cap-drop=all --cap-add=CHOWN,SETGID,SETUID,NET_BIND_SERVICE \
  docker.io/library/nginx:1.30.8-alpine
podman inspect bridge --format '{{.EffectiveCaps}}'
curl -s http://localhost:8080 | grep -o '<title>.*</title>'
```

```text
[CAP_CHOWN CAP_NET_BIND_SERVICE CAP_SETGID CAP_SETUID]
<title>Welcome to nginx!</title>
```

nginx now runs with four capabilities instead of eleven. Leave the container running if you go on reading, or remove it with `podman rm -f bridge`.

## What --privileged does

`--privileged` does the opposite. It gives the container every capability and turns off the seccomp filter and SELinux separation. A rootless privileged container still cannot do more than your user, but it removes the layers that protect you from a broken program. Use it only for jobs that need it, such as running Podman inside a container.

You now know how to read and cut down the capabilities of a container. A container with few capabilities can still change its own files, which the next layer stops.

## Common pitfalls

> [!WARNING]
> - `--cap-add` without `--cap-drop=all` adds to the eleven defaults instead of replacing them.
> - Capability names work with or without the `CAP_` prefix in `--cap-add`, but `podman inspect` always shows the prefix.
> - A program that fails after `--cap-drop=all` names the failed call in its log. Read `podman logs` before you add capabilities.
