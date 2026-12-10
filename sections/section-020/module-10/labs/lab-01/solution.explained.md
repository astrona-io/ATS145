---
title: Why it works
order: 20
summary: Why SELinux blocked the bind mount, what :Z changes and how the checks compare the labels.
---
# Serve A Host Folder On An SELinux Host — Why It Works

This page explains the denial and why the new container works.

## The denial

The `nginx` process in the container runs with the SELinux type `container_t`. The policy lets `container_t` read files of the type `container_file_t`. The folder `~/site-145` was made in a home directory, so it has the type `user_home_t`. `nginx` found the folder but could not read the page, and answered `403 Forbidden`.

## What :Z changes

With `:Z`, Podman relabels the folder and every file in it before the container starts. The new label has the type `container_file_t` and the two categories of this container, for example `c265,c718`. The container's process has the same categories, so it may read the files, and any other container with other categories may not. This is the private label the task asks for. `:z` would set the type without categories, which every container may read, so it does not pass the check `private-label`.

## Why the container had to be recreated

Mounts are fixed when Podman creates a container. Neither `podman restart` nor any other command changes them later, so you remove the container and run it again with the new `-v` flags. The page itself lives on the host, so nothing is lost.

## The volume

`podman volume create logbook-145` makes an empty named volume, and `-v logbook-145:/data` mounts it. Without the `create` step, `podman run` would create the volume as well.

## How the checks look

- `bind-mount-readable` checks that `bridge-145` runs, bind-mounts `/home/student/site-145` at `/usr/share/nginx/html` and serves the page on port 8145.
- `private-label` compares the label of `~/site-145` and `~/site-145/index.html` with the `MountLabel` of `bridge-145`.
- `data-volume` checks that `logbook-145` exists and is mounted at `/data` with the type `volume`.
