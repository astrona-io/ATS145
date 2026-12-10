#!/usr/bin/env bash
# Reference solution: export logbook-145 to ~/backup/logbook-145.tar,
# restore it into the new volume logbook-copy-145, and run bridge-145 with
# the image pages-145 mounted as its web root and a 16 MB tmpfs at /cache.
set -euo pipefail
lab="ats-145-lab-020-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student mkdir -p /home/student/backup
as_student podman volume export logbook-145 -o /home/student/backup/logbook-145.tar
as_student podman volume create logbook-copy-145
as_student podman volume import logbook-copy-145 /home/student/backup/logbook-145.tar
as_student podman run -d --name bridge-145 -p 8145:80 \
  --mount type=image,source=localhost/pages-145:1.0,destination=/usr/share/nginx/html \
  --tmpfs /cache:size=16m \
  docker.io/library/nginx:1.30.8-alpine
wait_as_student 30 curl -fsS http://localhost:8145
