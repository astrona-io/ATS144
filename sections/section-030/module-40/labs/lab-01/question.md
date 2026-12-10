# Lock Down A Rootless Web Server

You start as `student` on a Fedora 45 machine with Podman installed. The container `bridge-144` serves `docker.io/library/nginx:1.30.8-alpine` on host port 8144, but it was started with `--privileged` and with SELinux separation turned off.

1. `bridge-144` runs from the same image, is not privileged and keeps only the capabilities `CHOWN`, `SETGID`, `SETUID` and `NET_BIND_SERVICE`.
2. `bridge-144` has a read-only root filesystem.
3. `bridge-144` runs with `no-new-privileges`, the default seccomp filter and the SELinux type `container_t`.
4. `bridge-144` publishes container port 80 on host port 8144, and `http://localhost:8144` answers with the nginx welcome page.

Work as `student`, without `sudo`. Keep the name `bridge-144`.
