#!/usr/bin/env bash
# Reference solution: keep drafts, logs and the build files out of the build
# context, pass the version as a build argument and squash the new layers.
set -euo pipefail
lab="ats-145-lab-010-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
printf 'drafts/\n*.log\nContainerfile\n.containerignore\n' | write_student_file bridge-145/.containerignore
printf '%s\n' \
  'FROM docker.io/library/nginx:1.30.8-alpine' \
  'ARG VERSION=1.0' \
  'LABEL org.opencontainers.image.version=$VERSION' \
  'RUN echo "$VERSION" > /usr/share/nginx/html/version.txt' \
  'COPY . /usr/share/nginx/html/' |
  write_student_file bridge-145/Containerfile
as_student podman build --squash --build-arg VERSION=3.0 -t bridge-145:3.0 /home/student/bridge-145
