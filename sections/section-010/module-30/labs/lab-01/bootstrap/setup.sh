#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, a systemd user session for
# student, nginx in the rootless store and the folder ~/bridge-145 with the
# page, a drafts/ folder and a build log, but no Containerfile and no
# .containerignore yet.
set -euo pipefail
lab="ats-145-lab-010-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
printf '<h1>Bridge 145 build</h1>\n' | write_student_file bridge-145/index.html
printf '<h1>Next release, not ready</h1>\n' | write_student_file bridge-145/drafts/next.html
printf 'build ok\n' | write_student_file bridge-145/build.log
