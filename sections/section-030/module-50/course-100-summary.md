# Summary

A user without a subordinate range gets the error `no subuid ranges found for user` and the warning `Using rootless single mapping into the namespace` from every Podman command. Its user namespace then holds one UID, and images with files of other users fail to unpack with `potentially insufficient UIDs or GIDs available in user namespace`. `sudo usermod --add-subuids <start>-<end> --add-subgids <start>-<end> <user>` adds a range that overlaps no other user, and `podman system migrate`, run as that user, makes Podman use it. `podman unshare cat /proc/self/uid_map` then prints two lines.

Podman creates a container before it starts it, so a container whose start fails stays in the state `Created`. `podman ps -a` shows it. A port that another program holds makes pasta fail with `Address already in use`. `sudo ss -ltnp` names the program that holds the port, and `sudo podman ps` shows containers in root's store, which `podman ps` never lists. After the port is free, `podman start` starts the container with the settings it was created with.

Other rootless errors name their cause: a host port below 1024 gives `Permission denied`, `podman mount` must run inside `podman unshare`, a missing cgroup controller needs a `Delegate=` drop-in, `slirp4netns` has been replaced by pasta, and checkpointing needs root. `--log-level=debug` shows each step when an error says too little.

Key facts to remember:

- `podman system migrate` applies a new subordinate range.
- A failed start leaves the container in the state `Created`.
- Check both `podman ps -a` and `sudo podman ps -a`.

<!-- astrona:playground:destroy -->
