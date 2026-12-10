#!/usr/bin/env bash
# Reference solution: one container per user namespace mode, auto first
# because keep-id and nomap containers use the whole range, then the mount
# path of beacon-144 from inside the rootless user namespace.
set -euo pipefail
lab="ats-144-lab-020-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student podman run -d --name beacon-144 --userns=auto:size=4096 \
  docker.io/valkey/valkey:9.2.1-alpine >/dev/null
as_student podman run --name cargo-144 --userns=keep-id \
  -v /home/student/cargo-144:/data:Z docker.io/library/busybox:1.37.0 \
  sh -c 'id -u > /data/id.txt'
as_student podman run -d --name probe-144 --userns=nomap \
  docker.io/library/busybox:1.37.0 sleep infinity >/dev/null
as_student sh -c 'podman unshare podman mount beacon-144 > /home/student/beacon-144-rootfs.txt'
