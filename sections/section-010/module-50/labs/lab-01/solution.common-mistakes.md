---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Build And Push A Multi-Architecture Image — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Building as root

Symptom: the checks `manifest-list` and `manifest-pushed` fail, although `sudo podman manifest inspect localhost/pages-145:1.0` shows the list.

Fix: the checks read the store of `student`. Build and push again without `sudo`.

## A RUN step in the Containerfile

Symptom: the `linux/arm64` build fails on the `RUN` step, or the check `pages-files` fails.

Fix: keep only `FROM scratch` and `COPY index.html /index.html`. The machine has no emulation for `arm64` programs.

## Using -t instead of --manifest

Symptom: `podman manifest exists localhost/pages-145:1.0` exits with an error, and the check `manifest-list` fails.

Fix: `-t` names one image. Remove it with `podman rmi localhost/pages-145:1.0` and build again with `--manifest localhost/pages-145:1.0`.

## Building for one platform only

Symptom: `podman manifest inspect localhost/pages-145:1.0` lists only `amd64`, and the check `manifest-list` fails.

Fix: give both platforms, separated by a comma, to `--platform linux/amd64,linux/arm64`.

## Pushing with podman push

Symptom: the check `manifest-pushed` fails with `localhost:5000/pages-145:1.0 is a single image, not a manifest list`.

Fix: `podman push` of a list name uploads only the image for the machine's own platform. Push again with `podman manifest push --all localhost/pages-145:1.0 localhost:5000/pages-145:1.0`.
