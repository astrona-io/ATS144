# Subordinate IDs

A container image often has several users: root, a service user such as `nginx` and sometimes more. In a rootless container, all of them must map to some UID on the host. Your own UID covers only one of them, container root. The others need UIDs of their own, which the system sets aside for you ahead of time. These are subordinate IDs.

## /etc/subuid and /etc/subgid

Two files list the subordinate IDs of every user. `/etc/subuid` holds the user IDs and `/etc/subgid` the group IDs:

```sh
grep student /etc/subuid /etc/subgid
```

```text
/etc/subuid:student:589824:65536
/etc/subgid:student:589824:65536
```

Each line has three fields separated by colons:

- the user name, `student`;
- the first ID of the range, `589824`;
- the number of IDs in the range, `65536`.

So `student` owns the UIDs 589824 to 655359 on the host. No account uses them, and no other user gets an overlapping range. `useradd` on Fedora writes a range of 65536 IDs for every new user. The numbers on your machine can differ.

If a user has no line in these files, Podman can map only one UID, and images with more than one user fail to start. An administrator adds a range with `sudo usermod --add-subuids 589824-655359 --add-subgids 589824-655359 student`.

## Who may use the range

A normal process cannot write a user namespace map that names other UIDs. Two small programs with extra rights, `newuidmap` and `newgidmap`, check the ranges in `/etc/subuid` and `/etc/subgid` and write the map for Podman. They come with the package `shadow-utils`.

## Read the map

Podman builds the map from your UID and your range:

| Inside the namespace | On the host | Count |
|---|---|---|
| 0 | 1001 (your UID) | 1 |
| 1 | 589824 | 65536 |

You read the real map in `/proc/self/uid_map`. It has the columns: first ID inside, first ID outside, count. Run it in a container:

```sh
podman run --rm docker.io/library/busybox:1.37.0 cat /proc/self/uid_map
```

```text
         0       1001          1
         1     589824      65536
```

To find the host UID of a container UID above 0, add the container UID to the start of the range and subtract 1. The `nginx` user, UID 101, maps to 589824 + 101 - 1 = 589924. That is the `HUSER` you saw for the nginx workers.

![Diagram: container UID 0 maps to student 1001; container UIDs 1 to 65536 map to the host range 589824 to 655359](images/uid-map.svg)

## Step inside with podman unshare

`podman unshare` runs a command in the same kind of user namespace that your containers use, but without a container. Inside it, you are root and the files of the host show their container owners:

```sh
podman unshare cat /proc/self/uid_map
podman unshare id -u
```

```text
         0       1001          1
         1     589824      65536
0
```

`podman unshare` is the tool to inspect and repair files that a container created. Your normal shell cannot change a file that belongs to UID 589924, because that UID is not you. Inside `podman unshare` you are root of the namespace, which owns the whole range, so you can.

You can now read the map and step into it. The next part puts it to work on a bind-mounted folder.

## Common pitfalls

> [!WARNING]
> - The second field of `/etc/subuid` is the start of the range, not the end.
> - A container UID N above 0 maps to start + N - 1, not start + N, because UID 0 takes your own UID.
> - `podman unshare` is not a container. It does not change files of an image; it only gives you the namespace view of the host files.
