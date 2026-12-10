# Delegate More Controllers

Some limits need a controller that systemd does not delegate by default. Pinning a container to a set of CPUs with `--cpuset-cpus` needs `cpuset`, and disk limits such as `--device-read-bps` need `io`. A normal user cannot change what systemd delegates, so an administrator adds the controllers once, for every user. This part shows the error you get without them and the drop-in file that fixes it.

## The error without the controller

Try to pin a container to CPU 0:

```sh
podman run --rm --cpuset-cpus 0 docker.io/library/busybox:1.37.0 true
```

The command fails with an error from the OCI runtime `crun` that starts with:

```text
Error: OCI runtime error: crun: controller `cpuset` is not available under /sys/fs/cgroup/user.slice/user-1001.slice/user@1001.service/
```

The full message goes on with the path of the container's cgroup. `crun` looked for the `cpuset` controller in the cgroup that systemd gave your user and did not find it. Podman checks nothing else here: the fix is in the configuration of systemd.

## Add a drop-in file for user@.service

A drop-in file adds settings to a unit without changing the file that came with the package. Drop-in files for `user@.service` go in `/etc/systemd/system/user@.service.d/` and apply to the user session of every user. Writing there needs root, so this step uses `sudo`. Create the folder:

```sh
sudo mkdir -p /etc/systemd/system/user@.service.d
```

Save this as `/etc/systemd/system/user@.service.d/delegate.conf`, for example with `sudoedit`:

```ini
[Service]
Delegate=cpu cpuset io memory pids
```

systemd adds the controllers of a drop-in file to the ones that the unit already lists, so `Delegate=cpuset io` would be enough. Naming all five keeps the file easy to read. Make systemd read the file:

```sh
sudo systemctl daemon-reload
```

Then check the result:

```sh
cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers
```

```text
cpuset cpu io memory pids
```

systemd turned on the new controllers for the running session, so you do not need to log out or reboot.

## Pin a container to a CPU

Now the same command works. Start a container on CPU 0 and read the CPUs it may use:

```sh
podman run -d --name probe --cpuset-cpus 0 docker.io/library/busybox:1.37.0 sleep infinity
podman exec probe cat /sys/fs/cgroup/cpuset.cpus.effective
podman inspect probe --format '{{.HostConfig.CpusetCpus}}'
podman rm -f probe
```

Both commands print `0`. `crun` wrote the value to `cpuset.cpus` in the container's cgroup, and the kernel now runs the container's processes only on CPU 0.

![Diagram: the drop-in file adds cpuset and io to the Delegate list; after daemon-reload, user@1001.service and the container's cgroup have all five controllers](images/delegate-drop-in.svg)

You now know how to read the controllers of a user, why a limit fails without its controller, and how an administrator adds controllers once for every user. The lab on the next page asks you to do both steps on a fresh machine.

## Common pitfalls

> [!WARNING]
> - Without `sudo systemctl daemon-reload`, systemd does not read the drop-in file, and the controllers stay the same.
> - The folder name is `user@.service.d`, with the `@`. A file in `~/.config/systemd/user/` changes units of the user session, not the unit that starts it.
> - Removing the drop-in file and running `daemon-reload` does not turn the controllers off at once in a running session.
