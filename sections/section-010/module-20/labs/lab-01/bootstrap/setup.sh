#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, busybox in the rootless store and
# the container cargo-144, which failed to write to its bind-mounted folder.
set -euo pipefail
lab="ats-144-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_BUSYBOX"
as_student mkdir -p /home/student/cargo-144/data
as_student chmod 0755 /home/student/cargo-144/data
as_student podman run --name cargo-144 --user 1000:1000 \
  -v /home/student/cargo-144/data:/data:Z docker.io/library/busybox:1.37.0 \
  sh -c 'echo ready > /data/ready.txt' >/dev/null 2>&1 || true
[[ "$(as_student podman inspect cargo-144 --format '{{.State.ExitCode}}')" != 0 ]]
