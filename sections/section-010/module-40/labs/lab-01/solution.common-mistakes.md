---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Build An Image With Buildah Commands Only — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Changing the working container after the commit

Symptom: `image-content` or `image-config` fails although `buildah config` or `buildah run` worked.

`buildah commit` takes a copy of the working container at that moment. A later change stays in the working container only. Commit again with the same name, then remove the working container.

## The shell form of the command

Symptom: `image-config` fails with "The default command ... is not".

`--cmd 'cat /beacon.txt'` is not the same as the JSON array `'["cat", "/beacon.txt"]'`. Run `buildah config` again with the JSON array, then commit again.

## Forgetting the working container

Symptom: `working-container-removed` fails with "A Buildah working container is still in the store".

`buildah commit` does not remove the working container. Run `buildah containers` and remove each one with `buildah rm`, or remove all of them with `buildah rm --all`.

## Building as root

Symptom: every check fails, although `sudo buildah images` lists the image.

`sudo buildah` works in root's store. Build again as `student`, without `sudo`, and remove root's working container with `sudo buildah rm --all`.

## The wrong image name

Symptom: a check fails with "Missing image localhost/beacon-145:1.0".

The image is `beacon-145` with the tag `1.0`. Commit again with that name; `buildah tag` can also add the name to an image you committed under another name.
