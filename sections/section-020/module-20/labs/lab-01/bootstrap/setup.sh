#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, busybox and valkey in the rootless
# store and an empty folder ~/cargo-144. No lab container exists yet.
set -euo pipefail
lab="ats-144-lab-020-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_BUSYBOX" "$IMAGE_VALKEY"
as_student mkdir -p /home/student/cargo-144
