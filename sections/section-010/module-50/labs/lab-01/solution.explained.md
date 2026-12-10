---
title: Why it works
order: 20
summary: Why a FROM scratch image builds for a foreign platform, what the manifest list holds and what the checks look at.
---
# Build And Push A Multi-Architecture Image — Why It Works

This page explains what each command does and how the grader sees the result.

## The Containerfile

`FROM scratch` starts from an empty image, and `COPY` only copies `index.html` from the build context. Neither step starts a program inside the image. That is why the `x86_64` machine can build the `linux/arm64` image without emulation: a `RUN` step would start an `arm64` program, which an `x86_64` processor cannot run. The check `pages-files` reads both files from your home directory and rejects a `RUN` step.

## The build

`podman build --platform linux/amd64,linux/arm64` runs one build per platform. Buildah, the build code inside Podman, writes the platform into each image's config. `--manifest localhost/pages-145:1.0` creates the manifest list and adds both images to it. The images themselves get no name; the list points to them by digest.

The check `manifest-list` runs `podman manifest exists` and `podman manifest inspect` as `student` and reads the platform of every entry. It then mounts the list into a `busybox` container with `--mount type=image` and reads `/pages/index.html`, so it knows the images hold your page. Podman picks the `linux/amd64` image for that mount, because it is the platform of the machine.

## The push

`podman manifest push --all` uploads every image the list points to, then the list itself, to `localhost:5000/pages-145:1.0`. The two images share one layer, because both hold the same `index.html`; the registry stores that blob once. The registry is listed as insecure in `/etc/containers/registries.conf.d`, so Podman uses plain HTTP without `--tls-verify=false`.

The check `manifest-pushed` asks the registry with `curl` for the manifest of `pages-145:1.0`, accepting an OCI image index or a Docker manifest list. It passes only when the answer is a list and names both platforms.
