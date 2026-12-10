# Run Containers In Three User Namespace Modes

You start as `student` on a Fedora 45 machine with Podman installed. The images `docker.io/library/busybox:1.37.0` and `docker.io/valkey/valkey:9.2.1-alpine` are in your store, and the folder `~/cargo-144` is empty.

1. The container `cargo-144`, from `busybox`, ran with `--userns=keep-id`, mounted `~/cargo-144` at `/data` and exited with code 0 after it wrote the output of `id -u` to `/data/id.txt`. On the host, `~/cargo-144/id.txt` belongs to `student`.
2. The container `beacon-144` runs `valkey` in an automatic user namespace of exactly 4096 IDs.
3. The container `probe-144` runs `busybox` with the command `sleep infinity` in a user namespace that does not map your own UID, but maps your whole subordinate range.
4. `~/beacon-144-rootfs.txt` holds the path of the mounted root folder of `beacon-144`, as `podman mount` prints it, and nothing else.

Work as `student`, without `sudo`.
