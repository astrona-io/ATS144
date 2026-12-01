#!/usr/bin/env bash
# Reference solution: give the folder to container UID 1000 and run cargo-144 again.
set -euo pipefail
lab="ats-144-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student podman unshare chown 1000:1000 /home/student/cargo-144/data
as_student podman start -a cargo-144
