#!/usr/bin/env bash
# Playground: Fedora 45 with the pinned Podman, busybox in the rootless store
# and no drop-in for user@.service in /etc, so cpuset is not delegated.
set -euo pipefail
lab="ats-144-playground-030-03"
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
