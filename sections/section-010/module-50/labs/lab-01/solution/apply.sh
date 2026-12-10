#!/usr/bin/env bash
# Reference solution: write the page and a FROM scratch Containerfile, build
# the manifest list for linux/amd64 and linux/arm64 and push it with every image.
set -euo pipefail
lab="ats-145-lab-010-05-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
printf '<h1>Pages 145 online</h1>\n' | write_student_file pages-145/index.html
printf 'FROM scratch\nCOPY index.html /index.html\n' | write_student_file pages-145/Containerfile
as_student podman build --platform linux/amd64,linux/arm64 --manifest localhost/pages-145:1.0 /home/student/pages-145
as_student podman manifest push --all localhost/pages-145:1.0 localhost:5000/pages-145:1.0
