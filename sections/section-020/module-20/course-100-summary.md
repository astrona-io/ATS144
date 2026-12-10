# Summary

Rootless Podman starts every container inside one user namespace that belongs to your user. In that namespace your UID is root, and your subordinate range from `/etc/subuid` holds the other IDs. `podman unshare` runs a command inside it. Commands that need root in that namespace, such as `podman mount`, work only through `podman unshare`, and the mounts they make are visible only inside it. `podman unshare sh -c '...'` runs several commands in one call.

The `--userns` option of `podman run` gives one container its own map inside the namespace. The default map uses the whole namespace and prints `null` in `{{json .HostConfig.IDMappings}}`. `keep-id` maps your UID to the same number in the container and runs the command as you, so files on a bind mount belong to you. `auto` gives the container a free block of the range that no other `auto` container uses, and `size=` sets its size. `nomap` maps the whole range but not your UID, so container root is a spare UID.

Key facts to remember:

- `podman unshare podman mount <container>` prints the path of the container's root filesystem.
- A map entry reads `<container ID>:<namespace ID>:<count>`; namespace ID 0 is your own UID.
- `keep-id` for files you edit later, `auto` to separate containers, `nomap` to keep your UID out.

<!-- astrona:playground:destroy -->
