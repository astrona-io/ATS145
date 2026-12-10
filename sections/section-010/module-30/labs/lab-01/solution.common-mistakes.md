---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Build A Lean, Versioned Web Image — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Containerfile and .containerignore end up in the image

Symptom: `context-filtered` fails with "holds /usr/share/nginx/html/Containerfile".

`COPY .` copies the build files too, unless `.containerignore` lists them. Add the lines `Containerfile` and `.containerignore`, then build again.

## The file is called .dockerignore or sits in the wrong folder

Symptom: `context-filtered` fails with "Missing file ~/bridge-145/.containerignore".

The check expects the name `.containerignore` in `~/bridge-145`, next to the `Containerfile`.

## The version is written into the Containerfile

Symptom: `version-set` fails with "does not declare the build argument VERSION".

`LABEL org.opencontainers.image.version=3.0` gives the right label, but the task asks for a build argument. Declare `ARG VERSION`, use `$VERSION` and pass `--build-arg VERSION=3.0`.

## The build argument is missing on the command line

Symptom: `version-set` fails with "does not have the label org.opencontainers.image.version=3.0".

Without `--build-arg VERSION=3.0`, the build uses the default from the `ARG` line. Build again with the flag.

## A build without --squash, or with --squash-all

Symptom: `one-new-layer` fails with "adds 2 layers", or with "is not built on docker.io/library/nginx:1.30.8-alpine".

A normal build adds one layer for `RUN` and one for `COPY`. `--squash-all` merges the base layers too, so the image no longer starts with the layers of `nginx`. Build again with `--squash`.

## Building as root

Symptom: every check fails, although `sudo podman images` lists the image.

`sudo podman build` stores the image in root's store. Build again as `student`, without `sudo`.
