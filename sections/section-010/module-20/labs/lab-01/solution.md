---
title: Terminal walkthrough
order: 10
summary: Give the bind-mounted folder to container UID 1000 with podman unshare chown and start cargo-144 again.
---
# Fix A Permission Error On A Bind-Mounted Folder — Solution

You solve this lab with `podman unshare chown` and `podman start`. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Read the error and the owner of the folder from both sides:

```sh
podman ps -a --filter name=cargo-144 --format '{{.Names}} {{.Status}}'
podman logs cargo-144
ls -ldn ~/cargo-144/data
podman unshare ls -ldn ~/cargo-144/data
```

```text
cargo-144 Exited (1) 2 minutes ago
sh: can't create /data/ready.txt: Permission denied
drwxr-xr-x. 2 1001 1001 6 Dec  1 12:00 /home/student/cargo-144/data
drwxr-xr-x. 2 0 0 6 Dec  1 12:00 /home/student/cargo-144/data
```

In the container the folder belongs to UID 0, but the process runs as UID 1000. Every check fails at this point.

## Step 2: run the container again with a fixed folder (check `cargo-exited-ok`)

Give the folder to UID 1000 as the container sees it, then run the same container again:

```sh
podman unshare chown 1000:1000 ~/cargo-144/data
podman start -a cargo-144
podman ps -a --filter name=cargo-144 --format '{{.Names}} {{.Status}}'
```

```text
cargo-144 Exited (0) 2 seconds ago
```

The check `cargo-exited-ok` passes.

## Step 3: check the file (check `ready-file`)

```sh
cat ~/cargo-144/data/ready.txt
```

```text
ready
```

The container wrote the file. The check `ready-file` passes.

## Step 4: check the modes (check `safe-permissions`)

```sh
ls -ldn ~/cargo-144/data ~/cargo-144/data/ready.txt
```

```text
drwxr-xr-x. 2 590823 590823 23 Dec  1 12:02 /home/student/cargo-144/data
-rw-r--r--. 1 590823 590823  6 Dec  1 12:02 /home/student/cargo-144/data/ready.txt
```

Only the owner may write. The check `safe-permissions` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
