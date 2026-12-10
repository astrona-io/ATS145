---
title: Why it works
order: 20
summary: How the two stages, --target and COPY --from fit together, and what the checks look at.
---
# Build A Two-Stage Web Image — Why It Works

This page explains what each command does and how the grader sees the result.

## The two stages

The Containerfile has two `FROM` lines, so Buildah, the build library inside `podman build`, builds two stages. The `build` stage starts from `busybox`, copies `status.txt` into `/src` and runs `sed`, the stream editor, which writes every line between `<p>` and `</p>` into `/out/index.html`. The second stage starts from `nginx` and is the last stage, so it becomes the image with the name from `-t`.

## The build stage on its own

`--target build` stops the build after the stage named `build`. Podman gives that stage the name `localhost/bridge-145-build:2.0`, so you can run it and read `/out/index.html`. The same stage also exists inside the full build: when you build the whole file next, Buildah reuses the cached steps and prints `Using cache`.

## The final image

`COPY --from=build` reads `/out/index.html` from the file system of the `build` stage and writes it into the `nginx` stage. Nothing else crosses over, so `/src`, `status.txt` and `/out` stay in the build stage. The final image is the `nginx` image with one extra layer that holds the page.

## The container

`podman run -d -p 8145:80` starts `nginx` in the background and publishes host port 8145 to port 80 in the container. The container runs rootless as `student`, and `nginx` serves `/usr/share/nginx/html/index.html` on port 80.

## How the checks look

- `build-stage` reads the Containerfile for a `busybox:1.37.0` stage named `build`, checks that the first layers of `localhost/bridge-145-build:2.0` are the layers of `busybox` and reads `/out/index.html` from it.
- `final-image` looks for `COPY --from=build` in the Containerfile, checks that `localhost/bridge-145:2.0` starts with the layers of `nginx` and reads the page from it.
- `no-build-files` runs `test ! -e /src` and `test ! -e /out` inside `localhost/bridge-145:2.0`.
- `page-served` checks that `bridge-145` runs that image, publishes port 8145 and answers with the page.
