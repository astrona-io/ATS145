#!/usr/bin/env bash
# Playground: Fedora 45 with the pinned Podman, a systemd user session for
# student and postgres and busybox in the rootless store.
set -euo pipefail
lab="ats-145-playground-030-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_POSTGRES" "$IMAGE_BUSYBOX"
