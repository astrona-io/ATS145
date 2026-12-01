---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Build And Push Your Own Web Image — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Building as root

Symptom: every check fails, although `sudo podman images` lists the image.

`sudo podman build` stores the image in root's store. Build again as `student`, without `sudo`.

## A changed page after the build

Symptom: `image-built` fails although `index.html` holds the right text.

The image keeps the page as it was during the build. Run `podman build -t bridge-145:1.0 .` again after every change, then tag and push again.

## Pushing the localhost/ name

Symptom: `image-pushed` fails and `podman push localhost/bridge-145:1.0` printed an error.

`localhost/` is not a registry address. Tag the image as `localhost:5000/bridge-145:1.0` and push that name.

## A tag from an older build

Symptom: `image-tagged` fails.

You rebuilt the image after tagging it, so the two names now point to different images. Run `podman tag` again, then push again.

## The wrong file or image name

Symptom: a check fails with "Missing file ~/bridge-145/..." or "Missing image ...".

The folder is `~/bridge-145`, the files are `index.html` and `Containerfile`, and the image is `bridge-145` with the tag `1.0`.
