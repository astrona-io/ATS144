# Podman Unshare

Every rootless container runs inside a user namespace that belongs to your user. A user namespace is a Linux kernel feature that gives a group of processes their own list of user IDs. Your normal shell is outside it, so some Podman commands and some files do not work from there. This part shows how `podman unshare` takes you inside, and what you can do there.

## A command that needs the namespace

`podman mount` mounts the root filesystem of a container on the host, so you can read its files with normal tools. Mounting a filesystem needs root, and in your normal shell you are not root. Try it with a running container:

```sh
podman run -d --name probe docker.io/library/busybox:1.37.0 sleep infinity
podman mount probe
```

```text
Error: cannot run command "podman mount" in rootless mode, must execute `podman unshare` first
```

Podman tells you what to do. `podman unshare` runs one command inside the rootless user namespace, where your user is root and holds your whole subordinate range. It also enters the mount namespace that rootless Podman uses, so the mounts you make there belong to Podman's view of the system.

## Mount a container's files

Run `podman mount` again, this time through `podman unshare`:

```sh
podman unshare podman mount probe
```

The command prints one path that ends in `/merged`, under `~/.local/share/containers/storage/overlay/`. The overlay storage driver builds that folder from the image layers and the container's own changes. The same path is in the container's details as `GraphDriver.Data.MergedDir`.

The mount exists only inside the namespace. A second `podman unshare` call sees it, but your normal shell does not. Run the commands that read the files in one `podman unshare` call, with `sh -c`:

```sh
podman unshare sh -c 'ls $(podman mount probe)/etc | head -5'
```

The shell inside the namespace runs `podman mount`, which prints the path again, and `ls` lists the first entries of the container's `/etc`. When you are done, unmount it:

```sh
podman unshare podman unmount probe
```

## What changes inside the namespace

Inside `podman unshare`, every UID is seen through the map of the namespace. Your own UID shows as root, and files that belong to host root show as `nobody`, because host root is not in the map. Compare the owner of your home folder inside and outside:

```sh
ls -ld ~
podman unshare ls -ld ~
```

Outside, `student` owns the folder. Inside, the same folder belongs to `root`, because UID 1001 is UID 0 in the namespace. Nothing changed on disk; only the view changed.

`podman unshare` also sets a few environment variables, so that scripts can find the storage of your user. `CONTAINERS_GRAPHROOT` names the folder of the container store, and `CONTAINERS_RUNROOT` names the folder of the runtime files:

```sh
podman unshare env | grep ^CONTAINERS_
```

```text
CONTAINERS_GRAPHROOT=/home/student/.local/share/containers/storage
CONTAINERS_RUNROOT=/run/user/1001/containers
```

Remove the container when you are done:

```sh
podman rm -f probe
```

You can now run commands inside your user namespace and reach the files of a container. Every container you started so far used the same kind of map, so the next question is how to give one container a different one.

## Common pitfalls

> [!WARNING]
> - `podman mount` in a normal shell fails in rootless mode. Run it through `podman unshare`.
> - A mount made in one `podman unshare` call is not visible in your normal shell. Read the files inside `podman unshare sh -c '...'`.
> - Files changed through the mounted folder change the container. Unmount it with `podman unshare podman unmount` when you are done.
