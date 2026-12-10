# What Rootless Means

Most container tools started with one design: a background service that runs as root and starts every container for you. That design works, but it means that every container, and every user who can talk to the service, is close to full control of the machine. Podman takes another path. It runs containers as the normal user who starts them, with no root rights at all.

This section explains what that means on the host. You see that a rootless container runs as your own user, even when the program inside thinks it is root. You compare the damage a broken rootless container can do with the damage of a rootful one. Last, you learn which jobs still need root on the host and how to decide between a rootless and a rootful Podman.

## What you will learn

The section moves from the idea to the decision:

- **Runs As Your User.** A rootless container is a set of processes that your own user owns, and its images live in your home directory.
- **Container Root Maps To You.** A user namespace maps root inside the container to your own user ID on the host.
- **A Smaller Blast Radius.** A process that escapes from a rootless container gets only your rights.
- **Rootful Or Rootless.** Some jobs, such as checkpointing a container, still need root, and rootful and rootless Podman keep separate stores.

## How this section works

The module has its own playground: a private Fedora Linux virtual machine with SELinux turned on and Podman installed, where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. The module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- check that your Podman runs rootless;
- show with `podman top` which host user runs each process of a container;
- explain why a rootless container does less damage than a rootful one;
- name jobs that still need root on the host;
- tell the store of rootful Podman from the store of your user.
