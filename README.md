<p align="center">
  <a href="https://astrona.io/courses/podman">
    <img src="https://astrona.io/courses/podman/domains/ATS144.svg" alt="ATS144: Rootless Containers, part of the Podman Fundamentals course on Astrona" width="100%">
  </a>
</p>

# Podman Fundamentals - Rootless Containers (ATS144)

Learn what rootless means, how user namespaces map the users of a container to your own, and how to limit, secure and troubleshoot rootless containers. This course is the third domain of Podman Fundamentals, the Astrona training path ATP027, and is 15% of the path. It is an Astrona course, not a certification.

You read how each idea works, try it in your own playground, and then prove it in a graded lab. Take the course on [Astrona](https://astrona.io/courses/podman).

## What you will learn

**What rootless means.** A rootless container runs as your user on the host. Root inside the container is your own user outside, which keeps the blast radius of a break-out small. A few jobs still need root, and rootful Podman keeps its own store.

- Runs As Your User
- Container Root Maps To You
- A Smaller Blast Radius
- Rootful Or Rootless

**User namespaces.** Read `/etc/subuid`, `/etc/subgid` and the UID map, and fix the owner of a bind-mounted folder. Step into the namespace with `podman unshare`, and choose another map for one container with `--userns=keep-id`, `auto` or `nomap`.

- Subordinate IDs
- Volume File Ownership
- Podman Unshare
- User Namespace Modes

**Limits and security.** See why ports below 1024 fail, how pasta and the rootless network namespace connect containers, and which cgroup controllers systemd delegates to your user. Lock a container down with capabilities, a read-only root, no-new-privileges, seccomp and SELinux, and repair the most common rootless errors.

- Low Ports
- Network And Storage
- pasta For One Container
- Networks You Create
- Controllers And Delegation
- Delegate More Controllers
- Capabilities
- Read-Only And No New Privileges
- Seccomp And SELinux
- Missing Subordinate IDs
- Containers That Do Not Start

## How the course works

- **Reading pages** explain one idea at a time, with real commands and output.
- **Playgrounds** are private, ungraded Fedora Linux virtual machines (QEMU) with SELinux enforcing, for following along as the normal user `student`.
- **Labs** give you a short task in a fresh virtual machine and grade the result.
- **Knowledge checks** close each module with a short quiz, and a final quiz closes the course.

You start playgrounds and labs with the `astrona` CLI. Linux is the default host; on macOS and Windows, Podman runs inside a Linux virtual machine that `podman machine` manages.

## Contributing

Found a mistake or want to improve something? See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Created by Astrona.io. Course content is licensed under [CC BY-NC-SA 4.0](LICENSE-CONTENT), and code under [AGPL v3](LICENSE). See [NOTICE](NOTICE) for details.
