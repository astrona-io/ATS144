# Summary

Podman protects every container with layers, and you can tighten each one. Capabilities split the power of root into single rights. A container gets eleven by default, and `podman inspect <container> --format '{{.EffectiveCaps}}'` lists them. `--cap-drop=all` removes all of them, and `--cap-add` gives back only the ones a program needs. nginx needs `CHOWN`, `SETGID`, `SETUID` and `NET_BIND_SERVICE`. A program that lacks a capability names the failed call in its log.

`--read-only` mounts the root filesystem without write access. Podman still mounts a `tmpfs` on `/dev`, `/dev/shm`, `/run`, `/tmp` and `/var/tmp`, and `--tmpfs <folder>` adds one more where a program must write, such as `/var/cache/nginx`. `--security-opt no-new-privileges` sets `NoNewPrivs: 1`, so no program in the container can gain rights when it starts.

Two layers are on without any option. The seccomp filter blocks system calls a container should not need, and `Seccomp: 2` in `/proc/1/status` shows that it is active. SELinux runs each container process with the type `container_t` and its own categories, so it can touch only files labelled for it. `--privileged`, `seccomp=unconfined` and `label=disable` turn these layers off, and are for finding problems, not for normal use.

Key facts to remember:

- `podman top <container> capeff label seccomp` shows three layers at once.
- `--cap-drop=all --cap-add=...` keeps only the listed capabilities.
- `--read-only` plus `--tmpfs` for the folders a program writes to.

<!-- astrona:playground:destroy -->
