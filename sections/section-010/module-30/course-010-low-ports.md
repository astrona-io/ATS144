# Low Ports

Web servers listen on port 80, mail servers on port 25, DNS servers on port 53. On Linux, the ports below 1024 are privileged: by default only root may open them. The rule is old. It let other machines trust that a service on a low port was started by the administrator. Rootless Podman runs as a normal user, so it meets this rule when it publishes a port.

## Try port 80

Publish nginx on host port 80:

```sh
podman run -d --name web -p 80:80 docker.io/library/nginx:1.30.8-alpine
```

```text
Error: pasta failed with exit code 1:
Listen failed for HOST TCP port */80: Permission denied
Couldn't listen on requested ports
```

pasta, the program that forwards published ports for rootless containers, tried to open port 80 on the host as `student`, and the kernel refused. On a system that uses the older `rootlessport` helper, the message reads `rootlessport cannot expose privileged port 80` instead.

The container was created, but it did not start:

```sh
podman ps -a --filter name=web --format '{{.Names}} {{.Status}}'
```

```text
web Created
```

The published ports of a container are fixed when it is created, so you cannot change them on this container. Remove it:

```sh
podman rm web
```

## The kernel setting

The limit is the kernel setting `net.ipv4.ip_unprivileged_port_start`. It holds the lowest port that a normal user may open. Read it with `sysctl`:

```sh
sysctl net.ipv4.ip_unprivileged_port_start
```

```text
net.ipv4.ip_unprivileged_port_start = 1024
```

`sysctl -n` prints the value alone, and the same value is in the file `/proc/sys/net/ipv4/ip_unprivileged_port_start`:

```sh
sysctl -n net.ipv4.ip_unprivileged_port_start
```

```text
1024
```

Despite the `ipv4` in its name, the setting covers IPv6 too.

## Use a port above 1024

The usual answer is to publish the container on a high port. The container still listens on port 80 inside its own network namespace, where it is root. Only the host side changes:

```sh
podman run -d --name web -p 8080:80 docker.io/library/nginx:1.30.8-alpine
podman port web
curl -s http://localhost:8080 | grep -o '<title>.*</title>'
```

```text
80/tcp -> 0.0.0.0:8080
<title>Welcome to nginx!</title>
```

![Diagram: host port 80 is refused for student because it is below 1024; host port 8080 forwards through pasta to port 80 in the container](images/low-ports.svg)

## Other ways out

When a service must answer on port 80, an administrator has three choices:

- **Lower the limit** for the whole machine, for example `sudo sysctl net.ipv4.ip_unprivileged_port_start=80`, and make it permanent in a file in `/etc/sysctl.d/`. Every user may then open port 80 and higher, not only you.
- **Forward the port** with the firewall from 80 to 8080, so the container keeps its high port.
- **Run a rootful container** for this one service, which gives up the protection of rootless.

The first two are changes to the host that need `sudo`, and the third gives up rootless. In most cases a high port, with a load balancer or a firewall rule in front of it, is the better design.

## Clean up

```sh
podman rm -f web
```

## Common pitfalls

> [!WARNING]
> - The limit is about the host port, the first number of `-p`. The container port can stay 80.
> - A container that failed to publish its port stays in the state `Created`. Remove it before you run it again with the same name.
> - Lowering `ip_unprivileged_port_start` opens the low ports to every user of the machine.
