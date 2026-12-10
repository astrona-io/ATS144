# Summary

`/etc/subuid` and `/etc/subgid` give each user a range of subordinate IDs, written as `user:start:count`. Fedora's `useradd` gives each new user 65536 IDs. The helper programs `newuidmap` and `newgidmap` check these ranges and write the map of a rootless user namespace for Podman.

The map has two lines: container UID 0 maps to your own UID, and container UIDs from 1 map to the start of your range. A container UID N above 0 is host UID start + N - 1. `/proc/self/uid_map` shows the map, and `podman unshare` runs a command in the same namespace, where you are root and the host files show their container owners.

A bind-mounted folder keeps its host owner. A folder that you own is UID 0 in the container, so a container that runs as another user cannot write to it, and the container fails with `Permission denied`. Three fixes work: `podman unshare chown <uid>:<gid> <folder>` gives the folder to the container user; `--userns=keep-id:uid=<uid>,gid=<gid>` maps your own UID to the container user; and the volume option `U` makes Podman change the owner at start. `chmod 777` hides the error and opens the folder to every user. `:Z` gives the folder the SELinux label of the container. Files a container user creates belong to a spare UID on the host, so remove them with `podman unshare rm`.

Key facts to remember:

- `user:start:count` in `/etc/subuid`; container UID N maps to start + N - 1.
- `podman unshare` shows and changes files the way the container sees them.
- Fix a bind-mount permission error with `podman unshare chown`, `--userns=keep-id` or `:U`, never with `chmod 777`.

<!-- astrona:playground:destroy -->
