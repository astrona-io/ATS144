#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, nginx in the rootless store and the
# container beacon-144, which failed to publish host port 80.
set -euo pipefail
lab="ats-144-lab-010-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
as_student podman run -d --name beacon-144 -p 80:80 docker.io/library/nginx:1.30.8-alpine >/dev/null 2>&1 || true
as_student podman container exists beacon-144
[[ "$(as_student podman inspect beacon-144 --format '{{.State.Running}}')" != true ]]
