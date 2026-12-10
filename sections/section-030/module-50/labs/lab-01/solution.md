---
title: Terminal walkthrough
order: 10
summary: Add a subordinate range for crew-144 with usermod and run podman system migrate as that user, then remove the root container that holds port 8144 and start bridge-144.
---
# Troubleshoot Two Broken Rootless Set-Ups — Solution

You solve this lab by reading two error messages and fixing their causes. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Run Podman as `crew-144` and read the ranges:

```sh
sudo -iu crew-144 podman unshare cat /proc/self/uid_map
grep -E '^(student|crew-144):' /etc/subuid /etc/subgid
```

Podman prints `no subuid ranges found for user "crew-144" in /etc/subuid` and the warning `Using rootless single mapping into the namespace`. The map has one line, and `crew-144` has no line in either file.

Then look at your own container:

```sh
podman ps -a --filter name=bridge-144 --format '{{.Names}} {{.Status}}'
podman start bridge-144
```

The container is `Created`, and `podman start` fails with `Listen failed for HOST TCP port */8144: Address already in use`. Every check fails at this point.

## Step 2: give crew-144 a range (check `crew-subids`)

Changing `/etc/subuid` and `/etc/subgid` needs root. Pick a range that no other line uses, for example 2000000 to 2065535:

```sh
sudo usermod --add-subuids 2000000-2065535 --add-subgids 2000000-2065535 crew-144
grep crew-144 /etc/subuid /etc/subgid
```

```text
/etc/subuid:crew-144:2000000:65536
/etc/subgid:crew-144:2000000:65536
```

The check `crew-subids` passes.

## Step 3: make Podman use the range (check `crew-full-map`)

The rootless user namespace of `crew-144` still exists with its old map, so Podman keeps using one UID. `podman system migrate` stops it, and the next Podman command creates a new namespace with the range:

```sh
sudo -iu crew-144 podman system migrate
sudo -iu crew-144 podman unshare cat /proc/self/uid_map
```

The map now has two lines: the UID of `crew-144`, and the range that starts at 2000000. The check `crew-full-map` passes.

## Step 4: find and remove the root container (check `root-cleared`)

Your own store has no other container on port 8144, so look at root's store:

```sh
sudo podman ps --format '{{.Names}} {{.Command}}'
sudo podman rm -f bridge-144
```

A root container with the same name, `bridge-144`, ran `httpd -f -p 8144` on the host network. After `podman rm -f` it is gone. The check `root-cleared` passes.

## Step 5: start your container (check `bridge-rootless`)

The container was created with the right settings and only failed to open its port, so start it again:

```sh
podman start bridge-144
curl -s http://localhost:8144 | grep -o '<title>.*</title>'
```

```text
bridge-144
<title>Welcome to nginx!</title>
```

The check `bridge-rootless` passes.

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
