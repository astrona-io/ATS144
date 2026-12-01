# Volume File Ownership

A bind mount puts a folder of the host into a container with `-v <host folder>:<container folder>`. The files keep their owners on the host. The container sees those owners through the user namespace map. When the two views do not agree, the container gets a permission error.

## The error

Create a folder and let a container that runs as UID 1000 write to it:

```sh
mkdir -p ~/demo/data
podman run --name writer --user 1000:1000 \
  -v ~/demo/data:/data:Z docker.io/library/busybox:1.37.0 \
  sh -c 'echo ready > /data/ready.txt'
```

```text
sh: can't create /data/ready.txt: Permission denied
```

The `:Z` at the end of the volume gives the folder the SELinux label of this container, so SELinux allows the access. The error comes from the user check, not from SELinux.

## Why it fails

Look at the folder from both sides:

```sh
ls -ldn ~/demo/data
podman unshare ls -ldn ~/demo/data
```

```text
drwxr-xr-x. 2 1001 1001 6 Dec  1 12:00 /home/student/demo/data
drwxr-xr-x. 2 0 0 6 Dec  1 12:00 /home/student/demo/data
```

On the host, `student` (UID 1001) owns the folder. In the namespace, that is UID 0, container root. The container process runs as UID 1000, which maps to host UID 590823. The folder has the mode `drwxr-xr-x`: only the owner may write. UID 1000 in the container is not the owner, so it may only read.

## Fix 1: give the folder to the container user

Change the owner of the folder to UID 1000 as the namespace sees it:

```sh
podman unshare chown 1000:1000 ~/demo/data
ls -ldn ~/demo/data
podman unshare ls -ldn ~/demo/data
```

```text
drwxr-xr-x. 2 590823 590823 6 Dec  1 12:00 /home/student/demo/data
drwxr-xr-x. 2 1000 1000 6 Dec  1 12:00 /home/student/demo/data
```

On the host the folder now belongs to 590823, the UID that container user 1000 maps to. Start the same container again:

```sh
podman start -a writer
podman ps -a --filter name=writer --format '{{.Names}} {{.Status}}'
```

```text
writer Exited (0) 2 seconds ago
```

`podman start` runs the container's command again, and this time it exits with code 0. The file belongs to the container user on the host:

```sh
ls -ln ~/demo/data
```

```text
-rw-r--r--. 1 590823 590823 6 Dec  1 12:00 ready.txt
```

You can read it, because it is world-readable, but you cannot change or remove it from your normal shell. Use `podman unshare rm` or `podman unshare chown` for that.

## Fix 2: map your own UID to the container user

`--userns=keep-id` changes the map, so that your own UID appears inside the container under the same number. With `uid=` and `gid=` you choose the number:

```sh
podman rm writer
podman run --name writer --user 1000:1000 \
  --userns=keep-id:uid=1000,gid=1000 \
  -v ~/demo/data:/data:Z docker.io/library/busybox:1.37.0 \
  sh -c 'echo ready > /data/ready.txt; id'
```

```text
uid=1000(1000) gid=1000(1000) groups=1000(1000)
```

Now UID 1000 in the container is `student` on the host, so it writes to the folder that `student` owns, and new files belong to `student`. This fix suits development, where you want to edit the files from your own shell.

## Fix 3: the U volume option

The volume option `U` tells Podman to change the owner of the folder to the container's user when the container starts, like an automatic `podman unshare chown`:

```sh
podman run --rm --user 1000:1000 -v ~/demo/data:/data:Z,U \
  docker.io/library/busybox:1.37.0 sh -c 'echo ready > /data/ready.txt'
```

`U` changes every file in the folder, which can take a long time on a big folder.

## What not to do

`chmod 777 ~/demo/data` also makes the error go away, because then every user may write. It also lets every other user of the machine write to the folder. Give the folder to the right user instead.

![Diagram: the folder owned by student is UID 0 in the container; after podman unshare chown 1000:1000 it is UID 1000 in the container and 590823 on the host](images/volume-ownership.svg)

## Clean up

```sh
podman rm -f writer
podman unshare rm -rf ~/demo
```

`podman unshare rm` removes the files that belong to the spare UIDs, which a plain `rm` cannot.

## Common pitfalls

> [!WARNING]
> - `chown 1000 ~/demo/data` without `podman unshare` fails: a normal user cannot give a file away.
> - `sudo chown 1000` gives the folder to host UID 1000, which is another account, not the container user.
> - `:Z` and `U` are different: `Z` sets the SELinux label, `U` sets the owner.
> - A plain `rm -rf` fails on files a container user created. Use `podman unshare rm -rf`.
