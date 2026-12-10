#!/usr/bin/env bash
# Reference solution: build localhost/beacon-145:1.0 with Buildah commands
# only (no Containerfile), then remove the working container.
set -euo pipefail
lab="ats-145-lab-010-04-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student buildah from --name beacon-145-build docker.io/library/busybox:1.37.0
as_student buildah run beacon-145-build -- sh -c 'echo "Beacon 145 online" > /beacon.txt'
as_student buildah config --cmd '["cat", "/beacon.txt"]' --env BEACON_MODE=orbit \
  --label org.opencontainers.image.title=beacon-145 --port 8145 beacon-145-build
as_student buildah commit beacon-145-build beacon-145:1.0
as_student buildah rm beacon-145-build
