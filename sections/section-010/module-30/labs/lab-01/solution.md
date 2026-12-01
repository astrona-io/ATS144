---
title: Terminal walkthrough
order: 10
summary: Remove the failed beacon-144, run it again on host port 8080 and save the unprivileged port limit.
---
# Publish A Rootless Web Server On Port 8080 — Solution

You solve this lab with `podman rm`, `podman run -p 8080:80` and `sysctl`. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

```sh
podman ps -a --filter name=beacon-144 --format '{{.Names}} {{.Status}} {{.Ports}}'
podman start beacon-144
```

```text
beacon-144 Created 0.0.0.0:80->80/tcp
Error: unable to start container "<container ID>": pasta failed with exit code 1:
Listen failed for HOST TCP port */80: Permission denied
Couldn't listen on requested ports
```

Host port 80 is below the limit for normal users. Every check fails at this point.

## Step 2: run the container on host port 8080 (check `beacon-published`)

The published ports are fixed when a container is created, so remove it and create it again:

```sh
podman rm -f beacon-144
podman run -d --name beacon-144 -p 8080:80 docker.io/library/nginx:1.30.8-alpine
podman port beacon-144
```

```text
80/tcp -> 0.0.0.0:8080
```

The check `beacon-published` passes.

## Step 3: fetch the page (check `serves-http`)

```sh
curl -s http://localhost:8080 | grep -o '<title>.*</title>'
```

```text
<title>Welcome to nginx!</title>
```

The check `serves-http` passes.

## Step 4: save the port limit (check `port-limit-recorded`)

```sh
mkdir -p ~/beacon-144
sysctl -n net.ipv4.ip_unprivileged_port_start > ~/beacon-144/port-start.txt
cat ~/beacon-144/port-start.txt
```

```text
1024
```

The check `port-limit-recorded` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
