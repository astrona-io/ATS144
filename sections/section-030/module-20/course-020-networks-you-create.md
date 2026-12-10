# Networks You Create

Containers on the default network each have their own pasta process and their own copy of the host address. That does not work for containers that must talk to each other by name. A network that you create with `podman network create` gives its containers private addresses on a bridge. A rootless user cannot create a bridge on the host, so rootless Podman builds one in a network namespace of its own.

## The rootless network namespace

Create a network, start a web server on it and publish its port:

```sh
podman network create starfleet
podman run -d --name bridge --network starfleet -p 8080:80 docker.io/library/nginx:1.30.8-alpine
podman exec bridge ip -4 -br addr
```

The container has an address of the network's subnet, such as `10.89.0.2/24`, not the address of the host. Rootless Podman keeps the bridge of that subnet in the rootless network namespace, one network namespace for each user that holds the bridges of all their networks. pasta connects that one namespace to the host. `podman unshare --rootless-netns` runs a command inside it:

```sh
podman unshare --rootless-netns ip -4 -br addr
```

The list shows the interface that pasta set up, with the host's address, and one `podman` bridge for each network that has a running container, such as `podman1` with `10.89.0.1/24`. The containers of `starfleet` connect to that bridge.

![Diagram: the bridge container on starfleet connects to the podman1 bridge in the rootless network namespace; pasta connects that namespace to the host, and rootlessport forwards host port 8080](images/rootless-netns.svg)

## rootlessport forwards the ports

On a network that you create, pasta does not forward the published ports. Podman starts a second program for each container, `rootlessport`, which listens on the host port as your user and copies each connection to the container:

```sh
ps -o user,comm -C rootlessport
curl -s http://localhost:8080 | grep -o '<title>.*</title>'
```

The `rootlessport` processes belong to `student`, and `curl` gets the nginx welcome page. Because `rootlessport` opens a new connection to the container, the web server sees a connection from inside the rootless network namespace, not the address of the real client.

The setting `rootless_port_forwarder` in the `[network]` table of `containers.conf` chooses this program. `rootlessport` is the default. The value `pasta` is experimental: it forwards ports through pasta and keeps the source address, and you may change it only when no container is running. Remove the container and the network:

```sh
podman rm -f bridge
podman network rm starfleet
```

## slirp4netns is gone

Older Podman versions also had `slirp4netns`, another user-space network program, and some guides still use `--network slirp4netns`. Podman 6 removed it, and pasta is the only rootless network program:

```sh
podman run --rm --network slirp4netns docker.io/library/busybox:1.37.0 true
```

```text
Error: slirp4netns support has been removed, use --network=pasta instead; for existing containers, run `podman system migrate`
```

The error names both fixes. For a new container, use `--network pasta` or leave the option out. A container created by an older Podman with `slirp4netns` keeps that setting, and `podman system migrate` moves it to pasta. In `containers.conf`, `default_rootless_network_cmd` also accepts only `pasta`.

You now know the two ways rootless Podman connects containers: pasta for each container on the default network, and one shared namespace with `rootlessport` for networks you create.

## Common pitfalls

> [!WARNING]
> - A web server on a network you create logs an address of the rootless network namespace, not the client's address, when `rootlessport` forwards the port.
> - `ip addr` on the host shows no `podman` bridge for a rootless network. Look inside with `podman unshare --rootless-netns`.
> - `--network slirp4netns` fails in Podman 6. Remove the option or use `--network pasta`.
