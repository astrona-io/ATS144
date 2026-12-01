<p align="center">
  <a href="https://astrona.io/courses/podman">
    <img src="https://astrona.io/courses/podman/domains/ATS144.svg" alt="ATS144: Rootless Containers, part of the Podman Fundamentals course on Astrona" width="100%">
  </a>
</p>

# Podman Fundamentals - Rootless Containers (ATS144)

Learn what rootless means, how user namespaces map the users of a container to your own, and where rootless Podman has limits. This course is the third domain of Podman Fundamentals, the Astrona training path ATP027, and is 15% of the path. It is an Astrona course, not a certification.

You read how each idea works, try it in your own playground, and then prove it in a graded lab. Take the course on [Astrona](https://astrona.io/courses/podman).

## What you will learn

**What rootless means.** A rootless container runs as your user on the host. Root inside the container is your own user outside, which keeps the blast radius of a break-out small.

- Runs As Your User
- Container Root Maps To You
- A Smaller Blast Radius

**User namespaces.** Read `/etc/subuid`, `/etc/subgid` and the UID map, step into the namespace with `podman unshare`, and fix the owner of a bind-mounted folder.

- Subordinate IDs
- Volume File Ownership

**Rootless limits.** See why ports below 1024 fail and publish on a high port instead, meet pasta, the rootless network program, and find the rootless store in your home directory.

- Low Ports
- Network And Storage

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
