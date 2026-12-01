#!/usr/bin/env bash
# Reference solution: publish beacon-144 on host port 8080 and record the port limit.
set -euo pipefail
lab="ats-144-lab-010-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student podman rm -f beacon-144 >/dev/null
as_student podman run -d --name beacon-144 -p 8080:80 docker.io/library/nginx:1.30.8-alpine >/dev/null
wait_as_student 30 curl -fsS http://localhost:8080
as_student mkdir -p /home/student/beacon-144
sysctl -n net.ipv4.ip_unprivileged_port_start | write_student_file beacon-144/port-start.txt
