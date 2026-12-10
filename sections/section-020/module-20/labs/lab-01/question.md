# Back Up A Volume And Serve Pages From An Image

You start as `student` on a Fedora 45 machine with SELinux enforcing and Podman installed. The volume `logbook-145` holds the station log, and the image `localhost/pages-145:1.0` holds the station web page. The team wants a backup of the log, a restored copy to test it, and a web server that serves the page straight from the image with a small in-memory cache.

1. `~/backup/logbook-145.tar` is a tar archive made by exporting the volume `logbook-145`.
2. The new volume `logbook-copy-145` holds the log restored from `~/backup/logbook-145.tar`.
3. The container `bridge-145` runs from `docker.io/library/nginx:1.30.8-alpine`, mounts the image `localhost/pages-145:1.0` at `/usr/share/nginx/html` and serves the page on `http://localhost:8145`.
4. `bridge-145` has a tmpfs mount at `/cache` with a size of 16 MB (`size=16m`).

Work as `student`. Do not change or remove `logbook-145` or `localhost/pages-145:1.0`.
