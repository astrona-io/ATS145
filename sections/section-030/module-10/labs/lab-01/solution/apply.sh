#!/usr/bin/env bash
# Reference solution: store the password as a secret and start PostgreSQL
# with POSTGRES_PASSWORD_FILE pointing to the secret file.
set -euo pipefail
lab="ats-145-lab-030-01-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
printf 'Orbit-145-Secret' | as_student podman secret create cargo-db-password-145 -
as_student podman run -d --name cargo-145 \
  --secret cargo-db-password-145 \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/cargo-db-password-145 \
  docker.io/library/postgres:18.7-alpine
wait_as_student 60 podman exec cargo-145 pg_isready -h 127.0.0.1 -U postgres
