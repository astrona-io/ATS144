#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman and nginx in the rootless store. The
# container bridge-144 serves nginx on host port 8144, but it runs with
# --privileged and with SELinux separation turned off.
set -euo pipefail
lab="ats-144-lab-030-04-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
as_student podman run -d --replace --name bridge-144 --privileged \
  --security-opt label=disable -p 8144:80 docker.io/library/nginx:1.30.8-alpine >/dev/null
wait_as_student 30 curl -fsS http://127.0.0.1:8144
