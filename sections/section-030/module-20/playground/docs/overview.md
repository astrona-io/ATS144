---
learning_objectives:
- Read how pasta and a rootless network connect containers
---
# Playground Guide: Rootless Networking

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed and the nginx and busybox images are in your store. Keep this shell open while you work through the pages of the module.

## Look at pasta

```sh
podman info --format '{{.Host.RootlessNetworkCmd}}'
podman run --rm docker.io/library/busybox:1.37.0 ip -4 -br addr
podman run --rm docker.io/library/busybox:1.37.0 cat /etc/resolv.conf
podman run --rm --network pasta:--map-gw docker.io/library/busybox:1.37.0 ip -4 route
```

## Create a network

```sh
podman network create starfleet
podman run -d --name bridge --network starfleet -p 8080:80 docker.io/library/nginx:1.30.8-alpine
curl -s http://localhost:8080 | grep -o '<title>.*</title>'
podman unshare --rootless-netns ip -4 -br addr
```

## Clean up

```sh
podman rm -f bridge
podman network rm starfleet
```

## Common pitfalls

> [!WARNING]
> - `slirp4netns` has been removed. Use `--network=pasta`.
> - The rootless network namespace holds the bridges of your networks; `ip addr` on the host does not show them.
