# Build A Lean, Versioned Web Image

You start as `student` on a Fedora 45 machine with Podman installed. The image `docker.io/library/nginx:1.30.8-alpine` is in your store. The folder `~/bridge-145` holds the page `index.html`, but also a `drafts/` folder and a `build.log` file that must never ship. Your team wants a release image that carries its version number and stays small.

1. The Containerfile in `~/bridge-145` builds on `docker.io/library/nginx:1.30.8-alpine` and copies the whole folder to `/usr/share/nginx/html/` with `COPY .`. A `~/bridge-145/.containerignore` keeps `drafts/`, `build.log`, `Containerfile` and `.containerignore` out of the image `localhost/bridge-145:3.0`.
2. The Containerfile declares the build argument `VERSION`. The image `localhost/bridge-145:3.0` is built with `VERSION` set to `3.0`, has the label `org.opencontainers.image.version=3.0` and holds the file `/usr/share/nginx/html/version.txt` with the text `3.0`.
3. `localhost/bridge-145:3.0` adds exactly one layer to the layers of `docker.io/library/nginx:1.30.8-alpine`.

Work as `student`, not as root. Do not change or delete the files that are already in `~/bridge-145`, and do not pull another base image.
