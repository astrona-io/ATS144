# User Namespace Modes

By default, every rootless container gets the same map: container root is your own UID, and container UIDs from 1 upward use your subordinate range. That fits most images. It does not fit every job. A container that writes files for you should use your UID, and two containers that should not trust each other should not share IDs. The `--userns` option of `podman run` chooses another map for one container.

## How to read a container's map

A container's map is a second map inside your rootless user namespace. In there, ID 0 is your own UID and IDs 1 to 65536 are your subordinate range. `podman inspect` shows the container's map as `<container ID>:<namespace ID>:<count>`. Start a container with the default map and read it:

```sh
podman run -d --name probe docker.io/library/busybox:1.37.0 sleep infinity
podman inspect probe --format '{{json .HostConfig.IDMappings}}'
podman rm -f probe
```

```text
null
```

The default map is empty, because the container simply uses the whole namespace of your user. The modes below each fill it. Inside a container, `cat /proc/self/uid_map` prints the same map as columns of container ID, namespace ID and count.

## keep-id: your UID inside the container

`--userns=keep-id` maps your own UID to the same number inside the container and runs the container's command as that user. Files the container writes to a bind mount then belong to you on the host. Run it and read the map:

```sh
podman run --rm --userns=keep-id docker.io/library/busybox:1.37.0 id -u
podman run --rm --userns=keep-id docker.io/library/busybox:1.37.0 cat /proc/self/uid_map
```

```text
1001
         0          1       1001
      1001          0          1
      1002       1002      64535
```

The middle line maps container UID 1001 to namespace ID 0, which is `student`. The other lines map the rest of the container's UIDs to the subordinate range, so container root is now a spare UID. With `--userns=keep-id:uid=200,gid=200`, your UID appears inside the container as 200 instead. This helps when an image expects its user to have a fixed number.

## auto: a block of its own

`--userns=auto` gives the container a block of IDs from your subordinate range that no other `auto` container uses. With `size=` you choose how many IDs it gets. Start two containers and compare the host user of their root process:

```sh
podman run -d --name beacon-a --userns=auto:size=4096 docker.io/library/busybox:1.37.0 sleep infinity
podman run -d --name beacon-b --userns=auto:size=4096 docker.io/library/busybox:1.37.0 sleep infinity
podman top beacon-a user huser
podman top beacon-b user huser
```

Both containers run as root inside. On the host, `beacon-a` runs as the first UID of your range, 589824, and `beacon-b` as 589824 + 4096 = 593920. A process that escapes from one container cannot touch the files of the other, because they share no UIDs. Your own UID is in neither map. Remove both containers:

```sh
podman rm -f beacon-a beacon-b
```

## nomap: everything but your UID

`--userns=nomap` maps the whole subordinate range into the container, but leaves your own UID out. Container root becomes the first spare UID, so a process that escapes cannot touch your files:

```sh
podman run --rm --userns=nomap docker.io/library/busybox:1.37.0 cat /proc/self/uid_map
```

```text
         0          1      65536
```

The map has one line that starts at namespace ID 1, the first subordinate UID. `nomap` works only for rootless containers.

![Diagram: the default map, keep-id, auto and nomap, each showing which container UIDs map to student and which to the subordinate range](images/userns-modes.svg)

## Which mode to choose

The default map fits most containers. Use `keep-id` when a container must create files in your home folder that you can edit later. Use `auto` when containers of different jobs should not share IDs. Use `nomap` when the container needs a full range but must never act as your own user.

You now know how to choose the map of one container and how to read it. The lab on the next page asks you to run one container in each mode.

## Common pitfalls

> [!WARNING]
> - With `--userns=keep-id`, the container's command runs as your UID, not as root. A program that must start as root, such as nginx, fails to create its folders.
> - Two `auto` containers get separate blocks only when both use `--userns=auto`. A container with the default map can still use any UID of your range.
> - A container made with `keep-id` or `nomap`, even a stopped one, uses your whole range. A new `auto` container then fails with `not enough unused IDs in user namespace`. Start `auto` containers first, or remove the other container.
> - `{{json .HostConfig.IDMappings}}` prints `null` for the default map. That is normal: the container uses the whole namespace.
