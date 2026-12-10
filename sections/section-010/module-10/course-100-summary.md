# Summary

Rootless means that a normal user runs Podman and its containers, with no service that runs as root. `podman info --format '{{.Host.Security.Rootless}}'` prints `true` for a rootless Podman. The processes of a rootless container belong to the user who started them, and the images and containers live in that user's store, `~/.local/share/containers/storage`.

The program inside a container often runs as root, UID 0. A user namespace maps that UID to your own UID on the host, and maps every other container UID to a range of spare UIDs that belong to no account. `podman top <container> user huser` prints both users of each process: `USER` inside the container and `HUSER` on the host. `id -nu <uid>` turns a host UID into an account name.

Because container root is you, a process that escapes from a rootless container has only your rights. It cannot read `/etc/shadow` or change system files, and host root does not even exist inside the container's map: files that root owns show up as UID 65534, nobody. SELinux, capabilities and seccomp add more layers, and rootless keeps the damage small when the others fail. Your own files are still at risk, so mount only the folders a container needs.

Some jobs still need root on the host: ports below 1024 without a changed kernel setting, files of other users, checkpoint and restore, kernel modules, and more UIDs than your range holds. `sudo podman` runs a rootful Podman with its own store in `/var/lib/containers/storage`, so it never lists the containers or images of `student`. Rootful is not the same as privileged: a rootful container still has namespaces, capabilities, seccomp and SELinux, while `--privileged` turns most of them off in either mode.

Key facts to remember:

- Rootless: no root on the host, but root inside the container is normal.
- `podman top <container> user huser` compares the container user and the host user.
- Container root maps to your UID; other container users map to spare UIDs.
- A rootless escape gets your rights, never root's.
- Rootful and rootless Podman keep separate stores; use root only for jobs that need it.

<!-- astrona:playground:destroy -->
