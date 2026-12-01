#!/usr/bin/env bash
# Reference solution: write the page and the Containerfile, build, tag and push.
set -euo pipefail
lab="ats-145-lab-010-01-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
printf '<h1>Bridge 145 online</h1>\n' | write_student_file bridge-145/index.html
printf 'FROM docker.io/library/nginx:1.30.8-alpine\nCOPY index.html /usr/share/nginx/html/index.html\n' |
  write_student_file bridge-145/Containerfile
as_student podman build -t bridge-145:1.0 /home/student/bridge-145
as_student podman tag localhost/bridge-145:1.0 localhost:5000/bridge-145:1.0
as_student podman push localhost:5000/bridge-145:1.0
