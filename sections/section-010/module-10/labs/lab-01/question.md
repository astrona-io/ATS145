# Build And Push Your Own Web Image

You start as `student` on a Fedora 45 machine with Podman installed. The image `docker.io/library/nginx:1.30.8-alpine` is in your store, and a registry answers on `localhost:5000` over plain HTTP. Your team wants its status page in an image of its own, stored in that registry.

1. The folder `~/bridge-145` holds an `index.html` that contains the text `Bridge 145 online`, and a `Containerfile` that builds on `docker.io/library/nginx:1.30.8-alpine` and copies that page to `/usr/share/nginx/html/index.html`.
2. The image `localhost/bridge-145:1.0` is built from that folder.
3. The same image also has the name `localhost:5000/bridge-145:1.0`.
4. The registry on `localhost:5000` stores `bridge-145` with the tag `1.0`.

Work as `student`, not as root. Do not pull another base image.
