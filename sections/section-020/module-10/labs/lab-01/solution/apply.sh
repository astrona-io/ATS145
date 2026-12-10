#!/usr/bin/env bash
# Reference solution: recreate bridge-145 with a private SELinux label on
# the bind mount and the volume logbook-145 at /data.
set -euo pipefail
lab="ats-145-lab-020-01-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student podman rm -f bridge-145
as_student podman volume create --ignore logbook-145
as_student podman run -d --name bridge-145 -p 8145:80 \
  -v /home/student/site-145:/usr/share/nginx/html:ro,Z \
  -v logbook-145:/data \
  docker.io/library/nginx:1.30.8-alpine
wait_as_student 30 curl -fsS http://localhost:8145
