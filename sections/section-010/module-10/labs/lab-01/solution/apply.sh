#!/usr/bin/env bash
# Reference solution: run bridge-144 and save what podman top reports.
set -euo pipefail
lab="ats-144-lab-010-01-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student podman run -d --name bridge-144 docker.io/library/nginx:1.30.8-alpine >/dev/null
wait_as_student 30 sh -c '[ "$(podman top bridge-144 user huser | wc -l)" -gt 2 ]'
as_student mkdir -p /home/student/rootless-144
as_student podman top bridge-144 user huser | write_student_file rootless-144/top.txt
huser="$(as_student podman top bridge-144 user huser | awk '$1 == "root" { print $2; exit }')"
id -nu "$huser" | write_student_file rootless-144/root-maps-to.txt
