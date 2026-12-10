#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman and busybox in the rootless store.
# systemd delegates only its default cgroup controllers to the user session
# of student: no drop-in for user@.service exists in /etc.
set -euo pipefail
lab="ats-144-lab-030-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_BUSYBOX"
uid="$(student_uid)"
sudo rm -rf /etc/systemd/system/user@.service.d "/etc/systemd/system/user@$uid.service.d"
sudo systemctl daemon-reload
