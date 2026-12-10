# cgroups v2 Delegation Playground

This ungraded environment is a Fedora 45 virtual machine with SELinux enforcing and the pinned Podman 6.1.3. The learner works as `student`, who may use `sudo`, has a systemd user session and has `docker.io/library/busybox:1.37.0` preloaded in the rootless store. Setup removes any drop-in for `user@.service` from `/etc`, so systemd delegates only its default controllers. The guide in `docs/overview.md` holds a complete exercise. The configuration has no submission or grading fields. Runtime verification is pending.
