---
learning_objectives:
- Delegate cgroup controllers to a user and limit a rootless container
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode, cgroups version 2 and Podman 6.1.3 installed. It has two CPUs. You are logged in as `student`, a normal user who may use `sudo`. The image `docker.io/library/busybox:1.37.0` is in the container store of `student`. systemd delegates only its default cgroup controllers to the user session of `student`, so a rootless container cannot use `--cpuset-cpus` yet. No container exists.
