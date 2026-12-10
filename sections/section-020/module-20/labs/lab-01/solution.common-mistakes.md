---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Back Up A Volume And Serve Pages From An Image — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Importing into a volume that does not exist

Symptom: `Error: no volume with name "logbook-copy-145" found: no such volume`.

`podman volume import` does not create the volume. Run `podman volume create logbook-copy-145` first, then import again.

## Exporting without -o

Symptom: `backup-created` fails and no file appears in `~/backup`.

Without `-o`, `podman volume export` writes the archive to standard output. Add `-o ~/backup/logbook-145.tar`, or redirect the output into the file.

## Mounting the image as a volume name

Symptom: `image-mounted` fails and `curl` shows the default `nginx` page or an error.

`-v pages-145:/usr/share/nginx/html` creates an empty named volume called `pages-145`. Use `--mount type=image,source=localhost/pages-145:1.0,destination=/usr/share/nginx/html`.

## A tmpfs without a size

Symptom: `tmpfs-cache` fails although `/cache` exists.

`--tmpfs /cache` without `size=16m` is as large as half of the machine's memory. Recreate the container with `--tmpfs /cache:size=16m`.

## Forgetting the port

Symptom: `image-mounted` fails and `curl http://localhost:8145` cannot connect.

The container needs `-p 8145:80`. Mounts and ports are fixed when the container is created, so remove `bridge-145` and run it again.
