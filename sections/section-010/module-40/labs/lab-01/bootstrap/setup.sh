#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman and Buildah, a systemd user session
# for student and busybox in the rootless store. No image beacon-145 and no
# Buildah working container yet.
set -euo pipefail
lab="ats-145-lab-010-04-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_BUSYBOX"
