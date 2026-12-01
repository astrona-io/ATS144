# Publish A Rootless Web Server On Port 8080

You start as `student` on a Fedora 45 machine with Podman installed. A teammate created the container `beacon-144` from `docker.io/library/nginx:1.30.8-alpine` with `-p 80:80`, and it never started.

1. `beacon-144` runs rootless from `docker.io/library/nginx:1.30.8-alpine` and publishes container port 80 on host port 8080 only.
2. `http://localhost:8080` answers with the nginx welcome page.
3. `~/beacon-144/port-start.txt` holds the lowest host port a normal user may open, as the kernel setting reports it, and nothing else.

Work as `student`, without `sudo`, and do not change any kernel setting.
