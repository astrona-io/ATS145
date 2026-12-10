#!/usr/bin/env bash
# Reference solution: write the env file and the Valkey configuration file,
# store the password with the shell secret driver in ~/beacon-145/secrets
# and start beacon-145 with all three.
set -euo pipefail
lab="ats-145-lab-030-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
printf '# Settings for the beacon cache\nBEACON_MODE=orbit\nBEACON_REGION=north\n' |
  write_student_file beacon-145/beacon.env
printf 'maxmemory 64mb\nmaxmemory-policy allkeys-lru\n' |
  write_student_file beacon-145/valkey.conf
as_student mkdir -p /home/student/beacon-145/secrets
as_student chmod 700 /home/student/beacon-145/secrets
printf 'Beacon-145-Pass' | as_student podman secret create --driver shell \
  --driver-opts 'list=ls /home/student/beacon-145/secrets,lookup=cat /home/student/beacon-145/secrets/$SECRET_ID,store=cat > /home/student/beacon-145/secrets/$SECRET_ID,delete=rm /home/student/beacon-145/secrets/$SECRET_ID' \
  beacon-password-145 -
as_student podman run -d --name beacon-145 \
  --env-file /home/student/beacon-145/beacon.env \
  -v /home/student/beacon-145/valkey.conf:/usr/local/etc/valkey/valkey.conf:ro,Z \
  --secret beacon-password-145,type=env,target=VALKEY_PASSWORD \
  docker.io/valkey/valkey:9.2.1-alpine \
  sh -c 'exec valkey-server /usr/local/etc/valkey/valkey.conf --requirepass "$VALKEY_PASSWORD"'
wait_as_student 30 podman exec beacon-145 valkey-cli -a Beacon-145-Pass --no-auth-warning ping
