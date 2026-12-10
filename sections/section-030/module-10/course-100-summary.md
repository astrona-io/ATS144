# Summary

Ports below 1024 are privileged on Linux. The kernel setting `net.ipv4.ip_unprivileged_port_start`, 1024 by default, holds the lowest port a normal user may open, for IPv4 and IPv6. A rootless container that publishes host port 80 fails to start, with `Listen failed for HOST TCP port */80: Permission denied` from pasta, and stays in the state `Created`. Publish a high host port instead, such as `-p 8080:80`: the container port can stay 80. Lowering the setting, forwarding the port in the firewall or running a rootful container all need `sudo` and change the whole machine.

pasta, from the package `passt`, connects rootless containers to the network. It runs as your user, forwards packets through normal sockets of the host and opens each published port as a normal listening socket, which is why the port limit applies. `podman info --format '{{.Host.RootlessNetworkCmd}}'` names it. By default, the container gets the same address as the host's main interface.

Rootless Podman stores images, containers and volumes in `~/.local/share/containers/storage`, its configuration in `~/.config/containers/` and its runtime files in `/run/user/<uid>/containers`. Every user has their own copy of each image, and images count against the home directory. Clean up with `podman rmi`, `podman system prune` or `podman system reset`.

Key facts to remember:

- Rootless cannot publish host ports below `net.ipv4.ip_unprivileged_port_start` (1024).
- `-p 8080:80` publishes container port 80 on host port 8080.
- pasta gives rootless containers their network, as a process of your user.
- `~/.local/share/containers/storage` holds your images and containers.

<!-- astrona:playground:destroy -->
