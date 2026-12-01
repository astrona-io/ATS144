---
learning_objectives:
- Publish a rootless web server on a port above 1024
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`. The container `beacon-144` exists in the state `Created`: it was created with `-p 80:80` and could not start. The folder `~/beacon-144` does not exist.
