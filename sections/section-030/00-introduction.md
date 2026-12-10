# Limits And Security

A rootless container has only the rights of the user who starts it. That keeps the host safe, but it also sets limits: a normal user cannot open every port, cannot change the host network, and gets only the cgroup controllers that systemd hands over. This section explains those limits, how to work with them, and how to make a container even safer than the defaults.

You start with ports below 1024 and the program that connects rootless containers to the network. You then let a user set CPU and memory limits through cgroup delegation, and lock a container down with capabilities, a read-only root filesystem and security options. Last, you read the errors that rootless Podman prints most often and fix their causes.

## What you will learn

The section moves from the limits to the fixes:

- **Rootless Limits.** A normal user cannot open ports below 1024 by default, and rootless images live in your home directory.
- **Rootless Networking.** pasta gives each rootless container its network connection and forwards its published ports.
- **cgroups v2 Delegation.** systemd decides which cgroup controllers a user may use, and that decides which limits a rootless container can have.
- **Locking Down A Container.** `--cap-drop`, `--read-only`, `no-new-privileges`, seccomp and SELinux labels remove rights a container does not need.
- **Troubleshoot Rootless Errors.** Missing subordinate IDs, ports in use and missing controllers each print their own error.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine with SELinux turned on and Podman installed, where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- publish a rootless web server on a port above 1024 and explain why port 80 fails;
- explain how pasta connects a rootless container and forwards its ports;
- delegate cgroup controllers to a user and set CPU, memory and process limits;
- run a container with only the capabilities it needs and a read-only root filesystem;
- find and fix the cause of common rootless Podman errors.
