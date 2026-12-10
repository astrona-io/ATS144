---
learning_objectives:
- Choose a user namespace mode for a rootless container with --userns
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user with a subordinate UID and GID range in `/etc/subuid` and `/etc/subgid`. The images `docker.io/library/busybox:1.37.0` and `docker.io/valkey/valkey:9.2.1-alpine` are in the container store of `student`. The folder `~/cargo-144` exists and is empty. No container exists.
