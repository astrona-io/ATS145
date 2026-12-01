# Serve A Host Folder On An SELinux Host

You start as `student` on a Fedora 45 machine with SELinux enforcing and Podman installed. The container `bridge-145` runs `nginx` and should serve the page in `~/site-145` on port 8145, but `curl http://localhost:8145` answers `403 Forbidden`. The team also wants the container to keep its data in a named volume.

1. The container `bridge-145` runs from `docker.io/library/nginx:1.30.8-alpine`, bind-mounts `~/site-145` at `/usr/share/nginx/html` and serves the page on `http://localhost:8145`.
2. `~/site-145` and the files in it carry the private SELinux label of `bridge-145`, so no other container can read them.
3. The volume `logbook-145` exists and is mounted at `/data` in `bridge-145`.

Work as `student`. Do not change `~/site-145/index.html`, and do not turn off or change SELinux.
