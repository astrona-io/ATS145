---
learning_objectives:
- Write a two-stage Containerfile, build one stage with --target and keep build files out of the final image
---
# Playground Guide: Multi-Stage Builds

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. The images `docker.io/library/busybox:1.37.0` and `docker.io/library/nginx:1.30.8-alpine` are in your store. Keep this shell open while you work through the pages of the module.

## Build in two stages

Save this as `~/bridge/status.txt`:

```text
Bridge online
Sensors green
```

Save this as `~/bridge/Containerfile`:

```dockerfile
FROM docker.io/library/busybox:1.37.0 AS build
WORKDIR /src
COPY status.txt .
RUN mkdir /out && sed "s|.*|<p>&</p>|" status.txt > /out/index.html && date > build.log

FROM docker.io/library/nginx:1.30.8-alpine
COPY --from=build /out/index.html /usr/share/nginx/html/index.html
```

Build the image and look inside it:

```sh
cd ~/bridge
podman build -t bridge:2.0 .
podman run --rm localhost/bridge:2.0 cat /usr/share/nginx/html/index.html
podman run --rm localhost/bridge:2.0 ls /src
podman images
```

The last command shows the named image and a `<none>` row for the build stage.

## Build one stage and reuse it

```sh
podman build --target build -t bridge-build:2.0 .
podman run --rm localhost/bridge-build:2.0 ls /src /out
```

Save this as `~/reuse/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
COPY --from=localhost/bridge-build:2.0 /out/index.html /usr/share/nginx/html/status.html
```

```sh
cd ~/reuse
podman build -t reuse:1.0 .
podman run --rm localhost/reuse:1.0 cat /usr/share/nginx/html/status.html
```

## Try it yourself

Add a third line to `~/bridge/status.txt`, build `~/bridge` again with the tag `2.1` and see which steps say `Using cache`. Then remove the images you made:

```sh
podman rmi localhost/reuse:1.0 localhost/bridge-build:2.0 localhost/bridge:2.0 localhost/bridge:2.1
podman images
```

## Common pitfalls

> [!WARNING]
> - The last `FROM` in the file decides what the image is.
> - `COPY --from` reads a path from the other stage or image, not from your folder.
> - `podman image prune` removes every dangling image in your store, not only the ones from this build.
