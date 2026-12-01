#!/usr/bin/env bash
# Playground: Fedora 45 with the pinned Podman, a systemd user session for
# student, nginx and busybox in the rootless store and a registry on
# localhost:5000.
set -euo pipefail
lab="ats-145-playground-010-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX" "$IMAGE_BUSYBOX"
start_lab_registry
