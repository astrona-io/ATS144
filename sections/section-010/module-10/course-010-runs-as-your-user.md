# Runs As Your User

On many systems, containers start through a service that runs as root. You send a request, and the service creates the container with full administrator rights. Podman works without such a service. When you type `podman run`, the `podman` program itself prepares the container and hands it to the container runtime, and every process it starts belongs to you.

This part shows how to check that Podman runs rootless, and where you can see the owner of a container on the host.

## Check that Podman runs rootless

`podman info` reports whether the current Podman runs rootless. Pick the single field with `--format`:

```sh
podman info --format '{{.Host.Security.Rootless}}'
```

```text
true
```

`true` means that you run Podman as a normal user. The same command with `sudo` prints `false`, because then root runs Podman. Rootless Podman and root's Podman are two separate installations in practice: each has its own store of images and containers.

## A container is a process of yours

Start a small web server in the background:

```sh
podman run -d --name web docker.io/library/nginx:1.30.8-alpine
```

The container is a normal Linux process on the host. `podman inspect` tells you its process ID (PID) on the host, and the host's own `ps` command tells you who owns that process:

```sh
pid=$(podman inspect web --format '{{.State.Pid}}')
ps -o user,pid,comm -p "$pid"
```

```text
USER         PID COMMAND
student     4711 nginx
```

The PID on your machine is different, but the owner is `student`. The main process of the container belongs to the same user who typed `podman run`. No root service started it, and no root process stands behind it.

## Your user owns the files too

The images and the container files of a rootless user live in that user's home directory:

```sh
podman info --format '{{.Store.GraphRoot}}'
```

```text
/home/student/.local/share/containers/storage
```

Podman writes only to folders that you own. Another user on the same machine has their own store and does not see your containers in `podman ps`. Root's store is `/var/lib/containers/storage`.

## No sudo needed

Because everything belongs to you, you start, stop and remove your containers without `sudo`:

```sh
podman stop web
podman rm web
```

Using `sudo podman` would not help here. It talks to root's store, which does not hold `web`, and it would create root containers with root's rights, which is the opposite of what rootless is for.

You have seen that the container runs as `student` on the host. Inside the container, however, the program may believe that it is root. The next part compares these two views.

## Common pitfalls

> [!WARNING]
> - `sudo podman ps` lists root's containers, not yours. Run Podman as yourself.
> - Rootless does not mean "no root inside the container". It means "no root on the host".
> - A container you create with `sudo` is a rootful container with root's rights, even if you remove `sudo` later.
