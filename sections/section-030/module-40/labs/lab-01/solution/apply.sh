#!/usr/bin/env bash
# Reference solution: replace bridge-144 with a locked-down container that
# keeps only the capabilities nginx needs.
set -euo pipefail
lab="ats-144-lab-030-04-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student podman rm -f bridge-144 >/dev/null
as_student podman run -d --name bridge-144 \
  --cap-drop=all --cap-add=CHOWN,SETGID,SETUID,NET_BIND_SERVICE \
  --read-only --tmpfs /var/cache/nginx \
  --security-opt no-new-privileges \
  -p 8144:80 docker.io/library/nginx:1.30.8-alpine >/dev/null
