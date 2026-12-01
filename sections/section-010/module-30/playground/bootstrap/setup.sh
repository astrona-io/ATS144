#!/usr/bin/env bash
# Playground: Fedora 45 with the pinned Podman, a systemd user session for
# student and nginx 1.30.8-alpine in the rootless store.
set -euo pipefail
lab="ats-144-playground-010-03"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
