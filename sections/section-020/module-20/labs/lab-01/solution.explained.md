---
title: Why it works
order: 20
summary: What volume export and import do, how an image mount and a tmpfs mount differ from a volume, and how the checks look.
---
# Back Up A Volume And Serve Pages From An Image — Why It Works

This page explains each command and what the checks look at.

## The backup

`podman volume export` reads every file in a volume and writes them as one tar archive. With `-o`, it writes the archive to a file. The files sit at the top of the archive, so the listing shows `log.txt` and not a path with `/data` in it. The export works while a container uses the volume, but Podman does not pause that container, so a file that is being written can end up half-written in the archive.

## The restore

`podman volume import` unpacks a tar archive into a volume. It does not create the volume, so `podman volume create` comes first. The import adds files and replaces files with the same name. It never deletes files, so restoring into an empty volume gives an exact copy.

## The image mount

`--mount type=image` puts the file system of an image into the container at the destination you name. The image `pages-145` is built `FROM scratch` with only `index.html`, so it holds no program and cannot run by itself. The mount is read-only unless you add `rw=true`. The web page lives in the image, so you update it by building and mounting a new image tag.

## The tmpfs mount

`--tmpfs /cache:size=16m` mounts a file system that lives in memory. Its content is gone when the container stops. Without `size=`, the limit is half of the machine's memory. Podman keeps tmpfs mounts in `HostConfig.Tmpfs` of the container, not in the `Mounts` list.

## How the checks look

- `backup-created` reads `log.txt` from `~/backup/logbook-145.tar` and looks for both log entries.
- `volume-restored` checks that `logbook-copy-145` exists and that its `log.txt` holds both log entries.
- `image-mounted` checks that `bridge-145` runs from the `nginx` image, has a mount of the type `image` from `localhost/pages-145:1.0` at `/usr/share/nginx/html`, and serves the page on port 8145.
- `tmpfs-cache` checks that `bridge-145` has a tmpfs at `/cache` and that `df` in the container shows a size of 16384 KiB.
