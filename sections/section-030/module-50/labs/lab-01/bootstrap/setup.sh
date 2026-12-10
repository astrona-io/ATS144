#!/usr/bin/env bash
# Lab: two broken rootless set-ups on Fedora 45 with the pinned Podman.
# - The account crew-144 has no subordinate UID or GID range, and its
#   rootless Podman already runs with a single-UID user namespace.
# - A root container bridge-144 holds host port 8144, so the bridge-144
#   container of student, published on 8144, is stuck in the Created state.
set -euo pipefail
lab="ats-144-lab-030-05-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
copy_image root "$IMAGE_BUSYBOX"

crew=crew-144
if ! id -u "$crew" >/dev/null 2>&1; then
  sudo useradd -m -s /bin/bash "$crew"
fi
crew_uid="$(id -u "$crew")"
sudo sed -i "/^$crew:/d" /etc/subuid /etc/subgid
sudo loginctl enable-linger "$crew"
for attempt in $(seq 1 60); do
  sudo test -S "/run/user/$crew_uid/bus" && break
  sleep 2
done
as_crew() {
  (cd / && sudo -n -u "$crew" env HOME="/home/$crew" XDG_RUNTIME_DIR="/run/user/$crew_uid" \
    DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$crew_uid/bus" "$@")
}
as_crew podman unshare true >/dev/null 2>&1 || true
[[ "$(as_crew podman unshare cat /proc/self/uid_map 2>/dev/null | wc -l)" == 1 ]]

sudo podman run -d --replace --name bridge-144 --network host \
  docker.io/library/busybox:1.37.0 httpd -f -p 8144 -h /tmp >/dev/null
for attempt in $(seq 1 30); do
  curl -s -o /dev/null http://127.0.0.1:8144 && break
  sleep 1
done
as_student podman rm -f bridge-144 >/dev/null 2>&1 || true
as_student podman run -d --name bridge-144 -p 8144:80 \
  docker.io/library/nginx:1.30.8-alpine >/dev/null 2>&1 || true
[[ "$(as_student podman inspect bridge-144 --format '{{.State.Status}}')" == created ]]
