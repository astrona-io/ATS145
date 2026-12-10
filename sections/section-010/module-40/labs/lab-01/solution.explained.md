---
title: Why it works
order: 20
summary: What each Buildah command changes, why Podman sees the result and what the checks look at.
---
# Build An Image With Buildah Commands Only — Why It Works

This page explains what each Buildah command does and how the grader sees the result.

## The working container

`buildah from` creates a working container: a container that Buildah keeps in the store only so you can change its file system. It does not run a program. `--name beacon-145-build` gives it a fixed name; without the flag, Buildah names it after the image, here `busybox-working-container`.

`buildah run` starts the command after `--` inside the working container, with the file system of the working container. The shell writes `/beacon.txt` there. `buildah copy` would do the same job for a file that already exists on your machine.

## The configuration

An image is more than files. It also carries settings that a container engine reads when it starts a container. `buildah config` sets them on the working container: `--cmd` is the default command, `--env` an environment variable, `--label` a label and `--port` a port the program is expected to listen on. A JSON array after `--cmd` is the exec form, so the command runs without a shell.

## The commit

`buildah commit` turns the working container into an image. It keeps every layer of `busybox` and adds one new layer with your change. A name without a registry gets `localhost/` in front, so the image is `localhost/beacon-145:1.0`.

Buildah and rootless Podman use the same store in `~/.local/share/containers/storage`, so `podman run` finds the image at once. The working container is not needed after the commit; `buildah rm` removes it and leaves the image.

## How the checks look

- `image-content` checks that the first layers of `localhost/beacon-145:1.0` are the layers of `busybox:1.37.0`, then runs `cat /beacon.txt` in a container from the image.
- `image-config` reads `Cmd`, `Env`, `Labels` and `ExposedPorts` with `podman image inspect` and runs the image with its default command.
- `working-container-removed` checks that the image exists and that `buildah containers --quiet` prints nothing.
