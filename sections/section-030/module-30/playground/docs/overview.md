---
learning_objectives:
- Delegate cgroup controllers and limit a rootless container
---
# Playground Guide: cgroups v2 Delegation

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed and the busybox image is in your store. Keep this shell open while you work through the pages of the module.

## Read the controllers

```sh
podman info --format '{{.Host.CgroupsVersion}} {{.Host.CgroupManager}} {{.Host.CgroupControllers}}'
cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers
```

## Set limits

```sh
podman run -d --name probe --memory 128m --pids-limit 64 --cpus 0.5 docker.io/library/busybox:1.37.0 sleep infinity
podman exec probe cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/pids.max /sys/fs/cgroup/cpu.max
podman rm -f probe
```

## Delegate cpuset

```sh
podman run --rm --cpuset-cpus 0 docker.io/library/busybox:1.37.0 true
sudo mkdir -p /etc/systemd/system/user@.service.d
printf '[Service]\nDelegate=cpu cpuset io memory pids\n' | sudo tee /etc/systemd/system/user@.service.d/delegate.conf
sudo systemctl daemon-reload
podman run --rm --cpuset-cpus 0 docker.io/library/busybox:1.37.0 cat /sys/fs/cgroup/cpuset.cpus.effective
```

## Clean up

```sh
podman ps -a
```

## Common pitfalls

> [!WARNING]
> - A drop-in for `user@.service` takes effect only after `sudo systemctl daemon-reload`.
> - Rootless limits need cgroups version 2.
