---
learning_objectives:
- Troubleshoot a missing subordinate ID range and a port that another user's container holds
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user who may use `sudo`. The account `crew-144` has a home directory and a running systemd user session, but no line in `/etc/subuid` or `/etc/subgid`, and its rootless Podman has already run once. The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`, and the container `bridge-144` of `student` is in the state `Created`. Root's container store holds `docker.io/library/busybox:1.37.0`.
