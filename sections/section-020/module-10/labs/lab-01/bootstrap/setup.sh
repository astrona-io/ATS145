#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, a systemd user session for
# student, nginx in the rootless store, the page ~/site-145/index.html and
# the container bridge-145, which bind-mounts ~/site-145 without an SELinux
# label option, so nginx cannot read the page.
set -euo pipefail
lab="ats-145-lab-020-01-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
printf '<h1>Logbook 145 ready</h1>\n' | write_student_file site-145/index.html
as_student podman run -d --replace --name bridge-145 -p 8145:80 \
  -v /home/student/site-145:/usr/share/nginx/html:ro "${IMAGE_NGINX%@*}" >/dev/null
wait_as_student 30 curl -s -o /dev/null http://localhost:8145/
