# Compare The Container User And The Host User

You start as `student` on a Fedora 45 machine with Podman installed. The image `docker.io/library/nginx:1.30.8-alpine` is in your store. Show which host user runs the processes of a rootless container, with files in the folder `~/rootless-144`.

1. A container named `bridge-144` runs from `docker.io/library/nginx:1.30.8-alpine` in the rootless store of `student`.
2. `~/rootless-144/top.txt` holds the output of `podman top` for `bridge-144` with the two columns `USER` and `HUSER`, header included.
3. `~/rootless-144/root-maps-to.txt` holds the account name of the host user that runs the container's `root` process, and nothing else.

Work as `student`, without `sudo`, and keep `bridge-144` running.
