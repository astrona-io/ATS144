# Missing Subordinate IDs

Rootless Podman needs a range of subordinate UIDs and GIDs for each user. `useradd` adds a range for a new user on Fedora, but an account made by another tool, or copied from another machine, can be missing one. This part creates such an account, reads its errors and repairs it.

## Make a user without a range

Create a user called `scotty`, and delete the lines that `useradd` wrote for it in both files. Turn on lingering for the user too, so that it gets a systemd user session without logging in:

```sh
sudo useradd -m scotty
sudo sed -i '/^scotty:/d' /etc/subuid /etc/subgid
sudo loginctl enable-linger scotty
grep scotty /etc/subuid /etc/subgid
```

`grep` prints nothing. `sudo -iu scotty` runs one command in a login shell of `scotty`. Ask its Podman for the map of the user namespace:

```sh
sudo -iu scotty podman unshare cat /proc/self/uid_map
```

Before the map, Podman prints an error and a warning. Their messages are:

```text
cannot find UID/GID for user scotty: no subuid ranges found for user "scotty" in /etc/subuid - check rootless mode in man pages.
Using rootless single mapping into the namespace. This might break some images. Check /etc/subuid and /etc/subgid for adding sub*ids if not using a network user
```

The map that follows has one line, which maps root in the namespace to the UID of `scotty`, and nothing else. Podman still works, with one UID inside the namespace. Every image with files that belong to another user, such as `nobody`, then fails to unpack:

```sh
sudo -iu scotty podman pull docker.io/library/busybox:1.37.0
```

The pull ends with an error that contains `potentially insufficient UIDs or GIDs available in user namespace` and `lchown /home: invalid argument`. The error also names the fix: check `/etc/subuid` and `/etc/subgid`, then run `podman system migrate`.

![Diagram: the uid_map of a user without a range has one line; after usermod and podman system migrate it has two lines, one for the user's own UID and one for the subordinate range](images/subid-repair.svg)

## Add a range

`usermod --add-subuids` and `--add-subgids` add a range to the files. Pick a range that overlaps no other user. Read the files first:

```sh
cat /etc/subuid
```

Each line is `user:start:count`. A range from 2000000 to 2065535 lies above the ranges that `useradd` hands out on this machine. Add it to both files:

```sh
sudo usermod --add-subuids 2000000-2065535 --add-subgids 2000000-2065535 scotty
grep scotty /etc/subuid /etc/subgid
```

```text
/etc/subuid:scotty:2000000:65536
/etc/subgid:scotty:2000000:65536
```

## Apply the range

Podman of `scotty` already started its user namespace with the single mapping, and keeps it until it stops. `podman system migrate` stops the containers of that user and restarts its namespace with the new files:

```sh
sudo -iu scotty podman system migrate
sudo -iu scotty podman unshare cat /proc/self/uid_map
```

The map now has two lines, the user's own UID and the range of 65536 UIDs from 2000000, and the warning is gone. The pull now works too.

Remove the account when you are done:

```sh
sudo loginctl disable-linger scotty
sudo loginctl terminate-user scotty
sudo userdel -r scotty
```

You now know how a missing range shows up and how to repair it. The next part looks at containers that are created but never start.

## Common pitfalls

> [!WARNING]
> - Editing `/etc/subuid` alone is not enough. Podman uses the new range only after `podman system migrate`, or after all its processes have stopped.
> - Add the same range to `/etc/subgid`. A user with only a UID range still gets errors for files that belong to other groups.
> - A range that overlaps the range of another user lets the containers of both users touch each other's files. Always read the files before you add a range.
