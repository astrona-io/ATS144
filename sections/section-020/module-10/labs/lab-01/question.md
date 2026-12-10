# Fix A Permission Error On A Bind-Mounted Folder

You start as `student` on a Fedora 45 machine with Podman installed. The container `cargo-144` runs `busybox` as user `1000:1000` and writes `ready.txt` to the folder `~/cargo-144/data`, mounted at `/data`. It failed with `Permission denied`.

1. `cargo-144` exits with code 0, still from `docker.io/library/busybox:1.37.0`, as user `1000:1000`, with `~/cargo-144/data` mounted at `/data` and the same command.
2. `~/cargo-144/data/ready.txt` holds `ready`, written by the container.
3. Neither `~/cargo-144/data` nor `ready.txt` is writable by every user.

Work as `student`, without `sudo`. Do not use `chmod` to open the folder.
