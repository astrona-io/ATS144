# pasta For One Container

Each rootless container with the default network gets its own pasta process. pasta, from the package `passt`, connects the network namespace of the container to the network of the host through normal sockets of your user. Knowing its options explains how the container finds DNS, how it reaches the host and why its published ports behave as they do.

## Read the options of pasta

`podman info` names the network program of rootless Podman and the pasta package:

```sh
podman info --format '{{.Host.RootlessNetworkCmd}}'
podman info --format '{{.Host.Pasta.Package}}'
```

The first command prints `pasta`, and the second the version of the `passt` package. Start a web server with a published port, then print the command line of its pasta process:

```sh
podman run -d --name bridge -p 8080:80 docker.io/library/nginx:1.30.8-alpine
ps -o args= -C pasta,pasta.avx2
```

The line is long. These are the options Podman passed, in the order pasta received them, with the path of the network namespace left out:

```text
--config-net -t 8080-8080:80-80 --dns-forward 169.254.1.1 -u none -T none -U none --no-map-gw --quiet --map-guest-addr 169.254.1.2 --netns ...
```

Each option sets one part of the container's network:

- `--config-net` sets up the interface, the address and the routes inside the container. pasta copies the address of the host's main interface into the container.
- `-t 8080-8080:80-80` forwards TCP port 8080 of the host to port 80 of the container, from `-p 8080:80`. `-u` is the same for UDP. `-T none` and `-U none` turn off forwarding from the container to the host's ports.
- `--dns-forward 169.254.1.1` makes pasta answer DNS queries on that address and send them on to the DNS server of the host.
- `--map-guest-addr 169.254.1.2` makes that address reach the host itself.
- `--no-map-gw` stops the address of the default gateway from reaching the host.

## DNS and the host

Because of `--dns-forward`, the container's `/etc/resolv.conf` names pasta's address first:

```sh
podman exec bridge head -1 /etc/resolv.conf
```

```text
nameserver 169.254.1.1
```

pasta sends each query to the DNS server that the host uses, so names resolve the same way inside and outside the container. A program in the container reaches a service that listens on the host, for example on port 9000, at `169.254.1.2:9000`. The address of the host itself does not work for this, because pasta gave that address to the container.

pasta forwards each published port with a normal socket and hands the connection to the container with the source address it came from. A web server in the container therefore logs the real address of each client.

## Change the options

`--network pasta:<options>` passes extra pasta options for one container, separated by commas. `--map-gw` turns off `--no-map-gw`, so that the address of the default gateway reaches the host, as it does with many other container tools:

```sh
podman run --rm --network pasta:--map-gw docker.io/library/busybox:1.37.0 ip -4 route
```

The output shows the default route through the gateway of the host's network. Other options of pasta work the same way. For example, `-a` sets the address of the container, `-n` its netmask and `-g` its gateway.

To change the options for every container of your user, add them to `~/.config/containers/containers.conf`. Save this as `~/.config/containers/containers.conf`:

```toml
[network]
pasta_options = ["--map-gw"]
```

Podman reads the file at the start of each command, so the next `podman run` uses the option. Remove the file and the container to go back to the defaults:

```sh
rm ~/.config/containers/containers.conf
podman rm -f bridge
```

You now know what pasta does for one container and how to change it. A network that you create with `podman network create` works in another way.

## Common pitfalls

> [!WARNING]
> - `ip addr` in the container shows the address of the host. That is how pasta works; it is not a mistake.
> - The host's own address does not reach the host from the container. Use `169.254.1.2`, or `--network pasta:--map-gw` and the gateway address.
> - `pasta_options` changes every container of your user. Prefer `--network pasta:...` for one container.
