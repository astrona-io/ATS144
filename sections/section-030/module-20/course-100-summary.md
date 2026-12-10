# Summary

pasta is the only network program of rootless Podman 6. For a container on the default network, Podman starts one pasta process as your user. pasta copies the host address into the container, forwards each published port with `-t` or `-u`, and keeps the source address of each client. It answers DNS queries on `169.254.1.1` and sends them to the DNS server of the host. A container reaches the host itself at `169.254.1.2`, because the host's own address now belongs to the container.

`--network pasta:<options>` passes extra pasta options for one container, such as `--map-gw`, which lets the gateway address reach the host. `pasta_options` in the `[network]` table of `containers.conf` sets options for every container of your user.

A network you create with `podman network create` lives in the rootless network namespace, one namespace per user that holds a `podman` bridge for each network. pasta connects that namespace to the host, and `rootlessport`, a process of your user, forwards the published ports. `podman unshare --rootless-netns` runs a command inside that namespace. `slirp4netns` was removed in Podman 6, and `podman system migrate` moves old containers to pasta.

Key facts to remember:

- DNS inside the container: `169.254.1.1`. The host from the container: `169.254.1.2`.
- Default network: one pasta per container. Networks you create: one shared namespace and `rootlessport`.
- `--network slirp4netns` fails; use pasta.

<!-- astrona:playground:destroy -->
