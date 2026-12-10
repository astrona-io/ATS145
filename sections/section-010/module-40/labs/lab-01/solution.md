---
title: Terminal walkthrough
order: 10
summary: Start a working container from busybox, add the file, set the configuration, commit the image and remove the working container.
---
# Build An Image With Buildah Commands Only — Solution

You solve this lab with five Buildah commands. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

List the images and the Buildah working containers in your store:

```sh
buildah images
buildah containers
```

`buildah images` lists `docker.io/library/busybox` with the tag `1.37.0`, and `buildah containers` prints only its header line. Every check fails at this point.

## Step 2: create the working container and add the file

Create a working container from `busybox` with a name of your choice, then run a shell command inside it that writes the file:

```sh
buildah from --name beacon-145-build docker.io/library/busybox:1.37.0
buildah run beacon-145-build -- sh -c 'echo "Beacon 145 online" > /beacon.txt'
```

`buildah from` prints the name `beacon-145-build`. `buildah run` prints nothing when the command works. The image does not exist yet, so the check `image-content` still fails until Step 4.

## Step 3: set the image configuration

```sh
buildah config --cmd '["cat", "/beacon.txt"]' --env BEACON_MODE=orbit \
  --label org.opencontainers.image.title=beacon-145 --port 8145 beacon-145-build
```

`buildah config` prints nothing. It changes the settings that the image will carry: the default command, an environment variable, a label and a port.

## Step 4: commit the image (checks `image-content` and `image-config`)

```sh
buildah commit beacon-145-build beacon-145:1.0
podman run --rm localhost/beacon-145:1.0
```

`buildah commit` copies the layers and ends with `Writing manifest to image destination` and the ID of the new image; yours differs. The container prints `Beacon 145 online`. The checks `image-content` and `image-config` pass.

## Step 5: remove the working container (check `working-container-removed`)

```sh
buildah rm beacon-145-build
buildah containers
```

`buildah rm` prints the ID of the removed container, and `buildah containers` prints only its header line again. The image stays in your store. The check `working-container-removed` passes.

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
