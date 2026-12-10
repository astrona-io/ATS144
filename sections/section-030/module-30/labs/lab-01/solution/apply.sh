#!/usr/bin/env bash
# Reference solution: delegate every controller Podman uses to user sessions,
# start probe-144 with its limits and save the memory limit it reads.
set -euo pipefail
lab="ats-144-lab-030-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
sudo mkdir -p /etc/systemd/system/user@.service.d
printf '[Service]\nDelegate=cpu cpuset io memory pids\n' |
  sudo tee /etc/systemd/system/user@.service.d/delegate.conf >/dev/null
sudo systemctl daemon-reload
as_student podman run -d --name probe-144 --memory 128m --pids-limit 64 \
  --cpus 0.5 --cpuset-cpus 0 docker.io/library/busybox:1.37.0 sleep infinity >/dev/null
as_student sh -c 'podman exec probe-144 cat /sys/fs/cgroup/memory.max > /home/student/probe-144-memory.txt'
