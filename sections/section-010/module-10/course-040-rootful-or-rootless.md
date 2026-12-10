# Rootful Or Rootless

Rootless is the safe default, and most containers never need anything else. Some jobs still need root on the host, because they touch things that belong to the whole machine and not to one user. This part shows how to tell the two cases apart, and what changes when you run Podman as root.

## Two Podman set-ups on one machine

The same `podman` program runs in two modes. Run as a normal user, it is rootless. Run as root, for example with `sudo`, it is rootful: the container's root is the host's root. `podman info` tells you which mode answered:

```sh
podman info --format '{{.Host.Security.Rootless}}'
sudo podman info --format '{{.Host.Security.Rootless}}'
```

```text
true
false
```

The two modes do not share anything. Each one has its own container store, its own images and its own containers. Rootful Podman keeps its store in `/var/lib/containers/storage`, while `student` keeps it in `~/.local/share/containers/storage`:

```sh
sudo podman info --format '{{.Store.GraphRoot}}'
```

```text
/var/lib/containers/storage
```

So `podman ps` never shows a container that `sudo podman run` started, and `sudo podman images` does not list the images that you pulled as `student`. When a container seems to be missing, check the other store first.

## What still needs root

Most limits of rootless containers come from one rule: a normal user may change only what belongs to that user. A container that must change something of the whole machine needs a rootful Podman, or a one-time change by an administrator.

These jobs need root on the host:

- **Ports below 1024 on the host.** The kernel lets only root open them, unless an administrator lowers the kernel setting `net.ipv4.ip_unprivileged_port_start`.
- **Files of other users and system files.** A rootless container has your rights, so it cannot read `/etc/shadow` or back up the home folders of other users.
- **Checkpoint and restore.** `podman container checkpoint` saves the memory of a running container to disk, and Podman allows it only as root.
- **Kernel modules and host kernel settings.** A rootless container cannot load a kernel module or change a setting that applies to the whole host.
- **More user IDs than your range.** An image whose files belong to UIDs above the size of your subordinate range cannot be unpacked.

You can see the checkpoint rule at once. Start a container and try to checkpoint it:

```sh
podman run -d --name probe docker.io/library/busybox:1.37.0 sleep 600
podman container checkpoint probe
```

```text
Error: checkpointing a container requires root
```

Podman refuses before it does anything. Remove the container again:

```sh
podman rm -f probe
```

## Rootful is not the same as privileged

A rootful container is not a container without protection. Rootful Podman still gives each container its own namespaces, a small set of capabilities, a seccomp filter and an SELinux label. What changes is the user behind it: container root is host root, so a process that escapes acts as root on the whole machine.

`--privileged` is a different thing. It turns off most of those protections for one container, in either mode. A rootful and privileged container is the strongest and most dangerous set-up, and it is almost never needed.

## How to choose

Ask what the container must touch. If it touches only its own files, its own network and ports above 1024, run it rootless. If it must change the host itself, prefer a one-time change by an administrator that lets the rootless container work, such as a higher port or a new subordinate range. Run a container as root only when no such change exists, and then keep the other protections on.

You now know the jobs that still need root and how the two modes keep their own stores. The rest of the course works rootless and shows how to get the most out of it.

## Common pitfalls

> [!WARNING]
> - `sudo podman ps` and `podman ps` list two different sets of containers. A container is not lost; it is in the other store.
> - A rootful container is not privileged by default, and a rootless container can be privileged. The two options are separate.
> - Running every container as root to avoid one limit gives every container the power of host root.
