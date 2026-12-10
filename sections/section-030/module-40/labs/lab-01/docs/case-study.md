---
learning_objectives:
- Lock down a rootless container with capabilities, a read-only root filesystem and security options
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`. The container `bridge-144` runs from it with `--privileged` and `--security-opt label=disable` and publishes container port 80 on host port 8144.
