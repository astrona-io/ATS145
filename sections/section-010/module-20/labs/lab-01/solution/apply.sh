#!/usr/bin/env bash
# Reference solution: write a two-stage Containerfile, build the build stage
# and the final image, then serve the final image on port 8145.
set -euo pipefail
lab="ats-145-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
write_student_file bridge-145/Containerfile <<'CONTAINERFILE'
FROM docker.io/library/busybox:1.37.0 AS build
WORKDIR /src
COPY status.txt .
RUN mkdir /out && sed "s|.*|<p>&</p>|" status.txt > /out/index.html

FROM docker.io/library/nginx:1.30.8-alpine
COPY --from=build /out/index.html /usr/share/nginx/html/index.html
CONTAINERFILE
as_student podman build --target build -t bridge-145-build:2.0 /home/student/bridge-145
as_student podman build -t bridge-145:2.0 /home/student/bridge-145
as_student podman run -d --name bridge-145 -p 8145:80 localhost/bridge-145:2.0 >/dev/null
wait_as_student 30 curl -fsS http://localhost:8145/
