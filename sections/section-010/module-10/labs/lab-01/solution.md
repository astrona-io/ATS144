---
title: Terminal walkthrough
order: 10
summary: Run bridge-144, save podman top with the user and huser descriptors, and name the host user of container root.
---
# Compare The Container User And The Host User — Solution

You solve this lab with `podman run`, `podman top` and `id`. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Check that no container runs and that the folder does not exist yet:

```sh
podman ps -a
ls ~/rootless-144
```

`podman ps -a` prints only its header, and `ls` prints `ls: cannot access '/home/student/rootless-144': No such file or directory`. Every check fails at this point.

## Step 2: run the container (check `bridge-running`)

```sh
podman run -d --name bridge-144 docker.io/library/nginx:1.30.8-alpine
podman ps
```

`podman ps` lists `bridge-144` with the status `Up`. The check `bridge-running` passes.

## Step 3: save the two users (check `top-saved`)

The descriptors `user` and `huser` print the user inside the container and the user on the host:

```sh
mkdir -p ~/rootless-144
podman top bridge-144 user huser > ~/rootless-144/top.txt
cat ~/rootless-144/top.txt
```

```text
USER        HUSER
root        1001
nginx       589924
nginx       589924
```

Your numbers can differ. The check `top-saved` passes.

## Step 4: name the host user of container root (check `root-mapped`)

The `HUSER` of the `root` line is a UID. `id -nu` turns it into an account name:

```sh
huser=$(podman top bridge-144 user huser | awk '$1 == "root" { print $2; exit }')
id -nu "$huser" > ~/rootless-144/root-maps-to.txt
cat ~/rootless-144/root-maps-to.txt
```

```text
student
```

Container root is you. The check `root-mapped` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
