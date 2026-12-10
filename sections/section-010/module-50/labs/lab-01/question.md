# Build And Push A Multi-Architecture Image

You start as `student` on a Fedora 45 machine with Podman installed. Its processor is `x86_64`, and no emulation is set up. A registry answers on `localhost:5000` over plain HTTP. Your team serves a status page to `amd64` and `arm64` servers and wants one image name that works on both.

1. The folder `~/pages-145` holds an `index.html` that contains the text `Pages 145 online`, and a `Containerfile` that starts `FROM scratch`, copies that page to `/index.html` and has no `RUN` step.
2. The manifest list `localhost/pages-145:1.0` holds an image for `linux/amd64` and an image for `linux/arm64`, both built from that folder.
3. The registry on `localhost:5000` stores `pages-145:1.0` as a manifest list with both platforms.

Work as `student`, not as root. Do not install emulation packages.
