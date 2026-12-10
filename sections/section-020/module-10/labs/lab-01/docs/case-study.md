---
learning_objectives:
- Fix a permission error on a bind-mounted folder in a rootless container
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/busybox:1.37.0` is in the container store of `student`. The folder `~/cargo-144/data` belongs to `student` with the mode `755`. The container `cargo-144` ran once and exited with code 1, because it could not write to that folder.
