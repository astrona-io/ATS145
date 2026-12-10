# Build A Two-Stage Web Image

You start as `student` on a Fedora 45 machine with Podman installed. The images `docker.io/library/busybox:1.37.0` and `docker.io/library/nginx:1.30.8-alpine` are in your store, and `~/bridge-145/status.txt` holds the status lines of the bridge. Your team wants a web image that serves these lines as HTML, without the source file or the build tools inside.

1. `~/bridge-145/Containerfile` has a first stage `FROM docker.io/library/busybox:1.37.0 AS build` that turns every line of `status.txt` into a `<p>` element in `/out/index.html`. The image `localhost/bridge-145-build:2.0` is that stage, built on its own.
2. The same Containerfile has a last stage on `docker.io/library/nginx:1.30.8-alpine` that copies the page with `COPY --from=build` to `/usr/share/nginx/html/index.html`. The image `localhost/bridge-145:2.0` is built from the whole file.
3. `localhost/bridge-145:2.0` holds neither `/src` nor `/out`.
4. The container `bridge-145` runs `localhost/bridge-145:2.0` and serves the page on host port 8145.

Work as `student`, not as root. Do not pull other images and do not change `status.txt`.
