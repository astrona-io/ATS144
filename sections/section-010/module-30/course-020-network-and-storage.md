# Network And Storage

A normal user cannot create network devices on the host or write to the system folders. Rootless Podman still gives its containers a network and a place for their images. This part shows the program that connects the containers and the folders where rootless Podman keeps its data.

## pasta connects rootless containers

A rootful container gets a virtual network cable, a pair of `veth` devices, from the host into its network namespace. Creating such devices on the host needs root. Rootless Podman uses a program that runs as your user instead: pasta, from the package `passt`.

`podman info` names the program:

```sh
podman info --format '{{.Host.RootlessNetworkCmd}}'
```

```text
pasta
```

When you start a rootless container, pasta runs as a process of yours next to it:

```sh
podman run -d --name web -p 8080:80 docker.io/library/nginx:1.30.8-alpine
ps -o user,comm -C pasta,pasta.avx2
```

```text
USER     COMMAND
student  pasta.avx2
```

On x86_64 machines with AVX2 support, `pasta` starts a faster build of itself named `pasta.avx2`.

pasta works in user space. It reads the packets that the container sends, and sends them out through normal sockets of the host, the same way any program of yours talks to the network. For each published port, it opens a normal listening socket on the host as `student`. That is why the port limit of the previous part applies to it.

By default, pasta copies the address of the host into the container. Inside the container, the network interface has the same IPv4 address as the host's main interface:

```sh
ip -4 addr show | grep inet
podman exec web ip -4 addr show | grep inet
```

```text
    inet 127.0.0.1/8 scope host lo
    inet 10.0.2.15/24 brd 10.0.2.255 scope global dynamic noprefixroute eth0
    inet 127.0.0.1/8 scope host lo
    inet 10.0.2.15/24 brd 10.0.2.255 scope global noprefixroute eth0
```

The addresses on your machine can differ, but the two lists match. Containers on a network that you create with `podman network create` get addresses of their own instead, and pasta still connects that network to the outside.

```sh
podman rm -f web
```

## Rootless storage lives in your home

Rootless Podman keeps everything in folders that you own:

| What | Where |
|---|---|
| Images, containers, volumes | `~/.local/share/containers/storage` |
| Your configuration files | `~/.config/containers/` |
| Runtime files, removed at logout | `/run/user/<uid>/containers` |

```sh
podman info --format '{{.Store.GraphRoot}}'
ls ~/.local/share/containers/storage
```

```text
/home/student/.local/share/containers/storage
artifacts
db.sql
libpod
networks
overlay
overlay-containers
overlay-images
overlay-layers
secrets
storage.lock
userns.lock
volumes
```

Two things follow from this. First, every user has their own copy of each image, so ten users who pull the same image store it ten times. Second, images count against your home directory: a full disk or a disk quota on `/home` stops `podman pull`. Many files in this folder belong to the spare UIDs of your range, so use `podman rmi`, `podman system prune` or, to remove everything, `podman system reset`, never a plain `rm -rf`.

![Diagram: student runs a container whose network goes through the user process pasta and whose files live in ~/.local/share/containers/storage](images/rootless-network-storage.svg)

## Other limits

A few more things need root and are not open to a rootless container:

- Resource limits such as `--memory` work only when systemd delegates the cgroup controllers to your user. On Fedora, systemd delegates at least `memory`, `pids` and `cpu`; check yours with `cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers`.
- A rootless container cannot load kernel modules or change kernel settings of the host.
- The UIDs inside a container are limited to the size of your range in `/etc/subuid`.

## Common pitfalls

> [!WARNING]
> - `sudo podman images` shows root's store, not yours. Each user has their own images.
> - A plain `rm -rf ~/.local/share/containers` fails on files of the spare UIDs. Use `podman system reset`.
> - `ip addr` in the container shows the host's address with pasta. That is normal, not a mistake.
