#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, a systemd user session for
# student, nginx and busybox in the rootless store, the volume logbook-145
# with two log entries and the data image localhost/pages-145:1.0, built
# FROM scratch with one web page. No backup, no copy and no container yet.
set -euo pipefail
lab="ats-145-lab-020-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX" "$IMAGE_BUSYBOX"
as_student podman volume create --ignore logbook-145 >/dev/null
as_student podman run --rm --pull=never -v logbook-145:/data "${IMAGE_BUSYBOX%@*}" \
  sh -c 'printf "entry-145-1\nentry-145-2\n" > /data/log.txt'
build_directory="$(as_student mktemp -d /tmp/pages-145.XXXXXX)"
printf '<h1>Pages 145 online</h1>\n' | as_student tee "$build_directory/index.html" >/dev/null
printf 'FROM scratch\nCOPY index.html /index.html\n' | as_student tee "$build_directory/Containerfile" >/dev/null
as_student podman build -q -t localhost/pages-145:1.0 "$build_directory" >/dev/null
as_student rm -rf "$build_directory"
