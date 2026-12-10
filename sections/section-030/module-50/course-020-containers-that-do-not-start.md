# Containers That Do Not Start

A container that fails to start does not always disappear. Podman creates it first and starts it second, so a container whose start fails stays in the state `Created`. This part follows one such container to its cause, and then lists the other rootless errors you will meet most often.

## A port that someone else holds

Start a web server as root on host port 8081. It uses the host network, so it opens the port on the host itself:

```sh
sudo podman run -d --name holder --network host docker.io/library/busybox:1.37.0 httpd -f -p 8081 -h /tmp
```

Now start nginx as `student` on the same port:

```sh
podman run -d --name bridge -p 8081:80 docker.io/library/nginx:1.30.8-alpine
```

```text
Error: pasta failed with exit code 1:
Listen failed for HOST TCP port */8081: Address already in use
Couldn't listen on requested ports
```

pasta, the program that forwards ports for rootless containers, could not open the port. Podman had already created the container, so it is still there:

```sh
podman ps -a --filter name=bridge --format '{{.Names}} {{.Status}}'
```

```text
bridge Created
```

`podman ps` without `-a` lists only running containers, so it does not show `bridge` at all.

## Find who holds the port

`ss -ltn` lists the ports that are open on the host. Only root may see which process owns a port of another user, so run it with `sudo`:

```sh
sudo ss -ltnp 'sport = :8081'
```

The line ends with `users:(("httpd",pid=...,fd=3))`. A program called `httpd` holds the port. `podman ps` as `student` does not show it, because it runs in root's container store. Ask root's Podman:

```sh
sudo podman ps --format '{{.Names}} {{.Ports}} {{.Command}}'
```

The container `holder` is in the list. Decide which container should have the port. Here `bridge` should, so remove `holder` and start `bridge` again. `podman start` uses the settings that `podman run` gave the container:

```sh
sudo podman rm -f holder
podman start bridge
curl -s http://localhost:8081 | grep -o '<title>.*</title>'
```

```text
<title>Welcome to nginx!</title>
```

![Diagram: student's container bridge stays in the state Created because root's container holder already listens on host port 8081; after sudo podman rm -f holder, podman start bridge opens the port](images/port-held.svg)

Remove the container when you are done:

```sh
podman rm -f bridge
```

## Other rootless errors

The errors below come up often. Each one names its cause:

- `Listen failed for HOST TCP port */80: Permission denied`: a rootless container cannot publish a host port below 1024. Publish a high host port, such as `-p 8080:80`.
- `cannot run command "podman mount" in rootless mode, must execute `podman unshare` first`: the container store belongs to the user namespace. Run `podman unshare podman mount <container>`.
- `controller `cpuset` is not available under /sys/fs/cgroup/user.slice/...`: systemd does not delegate that cgroup controller to your user. An administrator adds it to `Delegate=` in a drop-in for `user@.service`.
- `slirp4netns support has been removed, use --network=pasta instead`: an old option or setting asks for `slirp4netns`. Use `--network=pasta`, and run `podman system migrate` for containers that already exist.
- `checkpointing a container requires root`: checkpoint and restore work only with `sudo podman`.

When an error names neither a cause nor a fix, run the same command again with `--log-level=debug`. Podman then prints each step it takes, and the last steps before the error show where it stopped.

You now know how to find out why a rootless container does not start. The lab on the next page gives you two broken set-ups to repair.

## Common pitfalls

> [!WARNING]
> - A failed `podman run` leaves the container behind. A second `podman run --name bridge` fails because the name is taken; use `podman start bridge` or remove it first.
> - `podman ps` hides containers that are not running. Use `podman ps -a` while you troubleshoot.
> - `podman ps` and `sudo podman ps` list two different stores. Check both when a port or a name is already taken.
