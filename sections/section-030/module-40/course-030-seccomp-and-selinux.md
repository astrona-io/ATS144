# Seccomp And SELinux

Capabilities, a read-only root and `no-new-privileges` are options you add. Two more layers are on for every container without any option: a seccomp filter and an SELinux label. You rarely change them, but you must know how to check that they are on, and which options turn them off.

## Read the layers of a container

`podman top` can print the security settings of each process. Start a container and read its capabilities, its SELinux label and its seccomp mode:

```sh
podman run -d --name probe docker.io/library/busybox:1.37.0 sleep infinity
podman top probe capeff label seccomp
```

The output has one line for the `sleep` process. `EFFECTIVE CAPS` lists the eleven default capabilities, `LABEL` shows a label such as `system_u:system_r:container_t:s0:c93,c559`, and `SECCOMP` shows `filter`. The next two sections explain the last two columns.

## The seccomp filter

seccomp, short for secure computing, is a kernel feature that limits which system calls a process may make. A system call is a request from a program to the kernel, such as opening a file or loading a kernel module. Podman passes a default filter to the OCI runtime `crun` that blocks calls a container should not need. The kernel shows the mode in `/proc/<pid>/status`:

```sh
podman exec probe grep Seccomp: /proc/1/status
```

```text
Seccomp:	2
```

`2` means that a filter is active. `--security-opt seccomp=unconfined` turns the filter off, and the same line then prints `0`. `--security-opt seccomp=<file>` loads your own filter from a JSON file instead. Write your own filter only when the default filter blocks a call that your program really needs.

## The SELinux label

SELinux, Security-Enhanced Linux, gives every process and every file a label, and its policy decides which labels may touch which. On Fedora, SELinux is in enforcing mode, and Podman starts each container process with the type `container_t`. Podman also adds two random category numbers, such as `c93,c559`, that differ for each container:

```sh
podman inspect probe --format '{{.ProcessLabel}}'
podman rm -f probe
```

The type `container_t` may only read and write files with the label `container_file_t`, and the categories stop one container from touching the files of another. That is why a host folder needs the `:Z` option before a container can use it: `:Z` gives the folder the label and categories of that container.

`--security-opt label=disable` turns this off for one container. Its process then runs with the type `spc_t`, which SELinux does not confine:

```sh
podman run --rm --security-opt label=disable docker.io/library/busybox:1.37.0 cat /proc/self/attr/current
```

```text
unconfined_u:unconfined_r:spc_t:s0
```

Use `label=disable` only to find out whether SELinux causes a problem, and then fix the label of the files instead.

## Putting the layers together

A locked-down container combines all of them. For nginx, that is four capabilities, a read-only root with a `tmpfs` for its cache, `no-new-privileges`, and the default seccomp filter and SELinux label:

```sh
podman run -d --name bridge -p 8080:80 \
  --cap-drop=all --cap-add=CHOWN,SETGID,SETUID,NET_BIND_SERVICE \
  --read-only --tmpfs /var/cache/nginx \
  --security-opt no-new-privileges \
  docker.io/library/nginx:1.30.8-alpine
podman top bridge capeff label seccomp
```

The first line of the output, for the nginx master process, shows the four capabilities, the type `container_t` and `filter`. The lines of the worker processes show `none` for the capabilities, because the workers run as the `nginx` user, which holds none. Remove the container when you are done:

```sh
podman rm -f bridge
```

You now know every layer that protects a rootless container and how to check each one. The lab on the next page gives you a container that has all of them turned off.

## Common pitfalls

> [!WARNING]
> - `--privileged` turns off the seccomp filter and SELinux separation together. Check `podman top <container> label seccomp` when a container seems too powerful.
> - `seccomp=unconfined` and `label=disable` are for finding a problem, not for normal use.
> - `podman top` shows the label of the process; `ls -Z` shows the label of a file. Both must fit for access to work.
