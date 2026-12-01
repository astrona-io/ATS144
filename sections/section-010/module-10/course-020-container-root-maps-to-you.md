# Container Root Maps To You

Many images start their program as root, because the program expects to bind ports, change file owners or switch to a smaller user. A rootless container gives the program what it expects: inside, it is root. Outside, on the host, the same process belongs to you. This part shows both views side by side.

## The view from inside

Run `id` in a container from the busybox image:

```sh
podman run --rm docker.io/library/busybox:1.37.0 id
```

```text
uid=0(root) gid=0(root) groups=10(wheel)
```

Inside the container the process has UID 0. It can change any file of the container's own file system, because inside the container it is root.

## The view from outside: podman top

`podman top` lists the processes of a container. With the descriptors `user` and `huser`, it prints two users for each process: the user inside the container and the user on the host.

```sh
podman run -d --name web docker.io/library/nginx:1.30.8-alpine
podman top web user huser
```

```text
USER        HUSER
root        1001
nginx       589924
nginx       589924
```

Read the output line by line:

- The first process is the nginx master process. Inside the container it runs as `root`. On the host, in the `HUSER` column, it runs as UID 1001, which is `student` on this machine.
- The other processes are nginx workers. nginx starts them as the user `nginx` of the image, UID 101 inside the container. On the host they run as a high UID that belongs to no account at all.

The numbers on your machine can differ. Find out which account a UID belongs to with `id -nu`:

```sh
id -u
id -nu 1001
```

```text
1001
student
```

So the root of the container is you. You can add `args` to see which command each process runs:

```sh
podman top web user huser args
```

```text
USER        HUSER       COMMAND
root        1001        nginx: master process nginx -g daemon off;
nginx       589924      nginx: worker process
nginx       589924      nginx: worker process
```

## How one process has two users

The Linux kernel gives the container a user namespace. A user namespace has a map that turns user IDs inside the namespace into user IDs outside. For a rootless container, Podman writes a map like this:

- UID 0 inside the container is your own UID outside.
- UID 1 and higher inside the container are taken from a range of spare UIDs that the system set aside for you.

When the kernel checks a permission on the host, such as opening a file, it uses the outside UID. When the program asks who it is, the kernel answers with the inside UID. That is why the same process is `root` and `student` at once.

![Diagram: inside the container, root and the nginx user; outside on the host, root maps to student and nginx maps to a high spare UID](images/root-maps-to-you.svg)

The next module explains where the range of spare UIDs comes from and how to read the map. For now it is enough to know that container root is you, and every other container user is a UID that no real account owns.

## Clean up

```sh
podman rm -f web
```

## Common pitfalls

> [!WARNING]
> - `podman top web` without descriptors shows only the inside users. Add `huser` to see the host users.
> - `HUSER` shows numbers when no account has that UID. That is normal for the spare range.
> - The worker UID on the host is not root and not you. A file it creates on a bind mount belongs to that high UID.
