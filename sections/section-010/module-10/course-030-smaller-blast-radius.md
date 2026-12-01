# A Smaller Blast Radius

Containers isolate a program, but no isolation is perfect. Bugs in the kernel, in the container runtime or in a careless configuration have let processes escape from containers before. Security people call the damage that one broken part can do its blast radius. Rootless containers keep that radius small.

## Rootful: escape means root

In a rootful container, root inside the container is UID 0 on the host, the real root. If a process escapes from such a container, or reaches a host folder that was mounted in by mistake, it acts with root's rights on the host. It can read every file, change system settings and take over every other container.

## Rootless: escape means you

In a rootless container, root inside is your normal user outside. A process that escapes has only your rights. It can damage your files, but not the system files, not the other users and not root's containers. Every other user inside the container is even weaker: it maps to a spare UID that owns no files on the host at all.

You can see this limit without any escape. Mount the host's `/etc` folder read-only into a container and try to read the password hashes in `/etc/shadow`:

```sh
podman run --rm --security-opt label=disable -v /etc:/host-etc:ro \
  docker.io/library/busybox:1.37.0 cat /host-etc/shadow
```

```text
cat: can't open '/host-etc/shadow': Permission denied
```

The process is root inside the container, but on the host it is `student`, and `student` may not read `/etc/shadow`. The option `--security-opt label=disable` turns SELinux off for this one container, so you see the user check alone. Without it, SELinux would block the read as well.

Look at the owner of the file from inside the container:

```sh
podman run --rm --security-opt label=disable -v /etc:/host-etc:ro \
  docker.io/library/busybox:1.37.0 ls -ln /host-etc/shadow
```

```text
----------    1 65534    65534          905 Dec  1 12:00 /host-etc/shadow
```

The file belongs to root on the host, but the container shows UID 65534, the "nobody" user. Host root is not part of the container's map, so the container cannot name it, and it surely cannot act as it.

## Several layers of protection

Rootless is one layer of protection, not the only one. A rootless container on Fedora also has:

- **SELinux**, which labels every container process and allows it to touch only files with the container label;
- **a small set of capabilities**, the pieces of root's power that the container keeps inside its namespace;
- **seccomp**, a filter that blocks system calls a container does not need.

Each layer stops some attacks. Rootless makes sure that if all the others fail, the attacker is still only a normal user.

![Diagram: an escape from a rootful container lands as host root; an escape from a rootless container lands as student with no rights on system files](images/blast-radius.svg)

## What rootless does not protect

Rootless protects the host and the other users from you and your containers. It does not protect your own files from your own containers: a process that escapes can read your SSH keys and change your home directory. Treat images you do not trust with care, even when they run rootless.

## Common pitfalls

> [!WARNING]
> - Turning SELinux off with `label=disable` is fine for a short test, not for normal work.
> - Mounting your whole home directory into a container gives the container your files, even when it runs rootless.
> - `--privileged` in a rootless container gives it all of your user's rights inside its namespace. It still cannot become host root, but it loses the other layers of protection.
