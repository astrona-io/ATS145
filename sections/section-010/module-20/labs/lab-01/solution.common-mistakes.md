---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Build A Two-Stage Web Image — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Building the full file with the build-stage name

Symptom: `build-stage` fails with "is not built on docker.io/library/busybox:1.37.0".

`podman build -t bridge-145-build:2.0 .` without `--target build` builds the whole file, so the image is the `nginx` stage. Build again with `--target build`.

## The stages in the wrong order

Symptom: `final-image` and `no-build-files` fail with "is not built on docker.io/library/nginx:1.30.8-alpine".

The last `FROM` in the file becomes the image. Put the `busybox` stage first and the `nginx` stage last, then build both images again.

## A different stage name

Symptom: `build-stage` fails with "has no stage FROM docker.io/library/busybox:1.37.0 AS build", or the build stops with `no stage or image found with that name`.

The stage must be named `build`, and `COPY --from=build` must use the same name.

## Copying the whole build folder

Symptom: `no-build-files` fails with "still holds /out from the build stage".

`COPY --from=build /out /out` copies the folder into the final image. Copy only the file, to `/usr/share/nginx/html/index.html`, and build again.

## The wrong container port

Symptom: `page-served` fails with "must publish host port 8145 to container port 80", or `curl` gets no answer.

`nginx` listens on port 80 inside the container. Remove the container with `podman rm -f bridge-145` and start it again with `-p 8145:80`.
