# Troubleshoot Two Broken Rootless Set-Ups

You start as `student` on a Fedora 45 machine with Podman installed. A new account, `crew-144`, gets the warning `Using rootless single mapping into the namespace` from every Podman command. Your own container `bridge-144`, from `docker.io/library/nginx:1.30.8-alpine` with `-p 8144:80`, never started.

1. `crew-144` has a subordinate UID range in `/etc/subuid` and a subordinate GID range in `/etc/subgid`, each of at least 65536 IDs, that overlap no range of another user.
2. The rootless Podman of `crew-144` uses that range: `podman unshare cat /proc/self/uid_map`, run as `crew-144`, prints a line for the account's own UID and a line for the range.
3. No container named `bridge-144` exists in root's container store.
4. Your `bridge-144` runs from the same image, publishes container port 80 on host port 8144, and `http://localhost:8144` answers with the nginx welcome page.

Do not delete or recreate the account `crew-144`. Run your own containers as `student`.
