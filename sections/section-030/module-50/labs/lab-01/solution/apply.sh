#!/usr/bin/env bash
# Reference solution: give crew-144 a subordinate range and migrate its
# rootless Podman, then remove the root container and start student's one.
set -euo pipefail
lab="ats-144-lab-030-05-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
crew_uid="$(id -u crew-144)"
sudo usermod --add-subuids 2000000-2065535 --add-subgids 2000000-2065535 crew-144
(cd / && sudo -n -u crew-144 env HOME=/home/crew-144 XDG_RUNTIME_DIR="/run/user/$crew_uid" \
  DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$crew_uid/bus" podman system migrate)
sudo podman rm -f bridge-144 >/dev/null
as_student podman start bridge-144 >/dev/null
