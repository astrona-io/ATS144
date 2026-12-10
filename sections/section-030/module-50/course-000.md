# Troubleshoot Rootless Errors

Most rootless problems come from a short list of causes: a user without a subordinate range, a port that another program holds, a container in the other store, or a feature that needs root. Each cause has its own error message, and the message usually names the fix. This module shows how to read those messages and repair each problem.

## What you will learn

After this module, you can:

- recognise the errors of a user without subordinate UIDs and GIDs;
- add a subordinate range with `usermod` and apply it with `podman system migrate`;
- find out why a container stays in the state `Created`;
- find a container that holds a port from root's container store;
- match the rootless errors for cgroups, `podman mount` and `slirp4netns` to their fixes.

## How the module is laid out

You start with **Missing Subordinate IDs**, which breaks a new account and repairs it. **Containers That Do Not Start** then follows a container that stays in the state `Created`, and walks through the other common rootless errors. The graded lab comes right after the last part, and asks you to repair two broken set-ups on one machine.

## Before you start

You should know what the files `/etc/subuid` and `/etc/subgid` hold, and how `podman unshare cat /proc/self/uid_map` shows the map of your user namespace. You should know how `-p` publishes a port and that `sudo podman` uses its own container store.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user who may use `sudo`. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`, and `busybox` is stored for root too. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
