---
learning_objectives:
- Publish rootless ports and find the rootless network and storage
---
# Playground Guide: Rootless Limits

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed and the nginx image is in your store. Keep this shell open while you work through the pages of the module.

## Hit the port limit

```sh
sysctl net.ipv4.ip_unprivileged_port_start
podman run -d --name web -p 80:80 docker.io/library/nginx:1.30.8-alpine
podman ps -a --filter name=web --format '{{.Names}} {{.Status}}'
podman rm web
```

## Publish a high port

```sh
podman run -d --name web -p 8080:80 docker.io/library/nginx:1.30.8-alpine
podman port web
curl -s http://localhost:8080 | grep -o '<title>.*</title>'
```

## Look at pasta and the store

```sh
podman info --format '{{.Host.RootlessNetworkCmd}}'
ps -o user,comm -C pasta,pasta.avx2
ip -4 addr show | grep inet
podman exec web ip -4 addr show | grep inet
podman info --format '{{.Store.GraphRoot}}'
ls ~/.local/share/containers/storage
```

## Clean up

```sh
podman rm -f web
```

## Common pitfalls

> [!WARNING]
> - The port limit is about the host port, the first number of `-p`.
> - A container that failed to publish its port stays `Created`; remove it before you reuse the name.
