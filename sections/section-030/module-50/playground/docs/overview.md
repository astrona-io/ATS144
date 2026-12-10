---
learning_objectives:
- Repair a missing subordinate range and a container stuck in Created
---
# Playground Guide: Troubleshoot Rootless Errors

You work in a shell on a Fedora 45 virtual machine, logged in as `student`, who may use `sudo`. Podman is installed and the nginx and busybox images are in your store; busybox is in root's store too. Keep this shell open while you work through the pages of the module.

## A user without a range

```sh
sudo useradd -m scotty
sudo sed -i '/^scotty:/d' /etc/subuid /etc/subgid
sudo loginctl enable-linger scotty
sudo -iu scotty podman unshare cat /proc/self/uid_map
sudo usermod --add-subuids 2000000-2065535 --add-subgids 2000000-2065535 scotty
sudo -iu scotty podman system migrate
sudo -iu scotty podman unshare cat /proc/self/uid_map
```

## A port that someone else holds

```sh
sudo podman run -d --name holder --network host docker.io/library/busybox:1.37.0 httpd -f -p 8081 -h /tmp
podman run -d --name bridge -p 8081:80 docker.io/library/nginx:1.30.8-alpine
podman ps -a --filter name=bridge --format '{{.Names}} {{.Status}}'
sudo ss -ltnp 'sport = :8081'
sudo podman rm -f holder
podman start bridge
```

## Clean up

```sh
podman rm -f bridge
sudo loginctl disable-linger scotty
sudo loginctl terminate-user scotty
sudo userdel -r scotty
```

## Common pitfalls

> [!WARNING]
> - A new range takes effect only after `podman system migrate` as that user.
> - `podman ps` never lists the containers of `sudo podman`.
