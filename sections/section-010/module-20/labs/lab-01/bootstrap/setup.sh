#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, a systemd user session for
# student, busybox and nginx in the rootless store and ~/bridge-145/status.txt.
set -euo pipefail
lab="ats-145-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_BUSYBOX" "$IMAGE_NGINX"
printf 'Bridge 145 online\nDeck sensors green\n' | write_student_file bridge-145/status.txt
