# Configure And Commit An Image

The working container now holds the files the image needs, but two things are missing. The image settings still come from `busybox`, and nothing has been saved as an image yet. This part sets the settings with `buildah config`, saves the image with `buildah commit`, removes the working container and runs the image with Podman.

## Set the image configuration

An image carries settings next to its files. A container engine such as Podman reads them when it starts a container from the image. In a Containerfile, the instructions `CMD`, `ENTRYPOINT`, `EXPOSE`, `ENV`, `LABEL` and `WORKDIR` set them. `buildah config` sets the same settings on a working container, with one flag each:

- `--cmd` sets the default command, like `CMD`.
- `--entrypoint` sets the program that always runs, like `ENTRYPOINT`. The default command then becomes its arguments.
- `--port` records a port the program listens on, like `EXPOSE`. It does not publish the port; `podman run -p` still does that.
- `--env` sets an environment variable, like `ENV`.
- `--label` adds a label, a key and value that describe the image, like `LABEL`.
- `--workingdir` sets the folder the command starts in, like `WORKDIR`.

Set the default command, a variable, a label, a port and the working directory in one call:

```sh
buildah config --cmd '["cat", "/beacon.txt"]' --env BEACON_MODE=orbit \
  --label org.opencontainers.image.title=beacon --port 8080 --workingdir /srv \
  busybox-working-container
```

`buildah config` prints nothing when it works. The value of `--cmd` is a JSON array, the same exec form you know from `CMD ["cat", "/beacon.txt"]`: the program runs directly, without a shell. Put the array in single quotes so your shell passes it to Buildah unchanged.

The settings only exist in the working container so far. `buildah config` does not create an image.

## Commit the image

`buildah commit` saves the working container as an image. It keeps every layer of the base image and adds one new layer with your changes, together with the settings:

```sh
buildah commit busybox-working-container beacon:1.0
```

Buildah prints a `Getting image source signatures` line, one `Copying` line for each layer and for the configuration, then `Writing manifest to image destination`. The last line it prints is the ID of the new image, which is different on every machine. A name without a registry part gets `localhost/` in front, so the image is called `localhost/beacon:1.0`.

`buildah images` lists the images in your store:

```sh
buildah images
```

The list shows `localhost/beacon` with the tag `1.0` next to the `busybox` base image, each with its image ID, age and size.

## Remove the working container

`buildah commit` leaves the working container in place, so you can change it further and commit again. When you are done, remove it with `buildah rm`:

```sh
buildah rm busybox-working-container
buildah containers
```

`buildah rm` prints the full ID of the removed container, and `buildah containers` prints only its header line. The image stays. `buildah rm --all` removes every working container in your store.

## Run the image with Podman

Buildah and rootless Podman use the same store, so Podman can start the image right away, without a push or a copy:

```sh
podman run --rm localhost/beacon:1.0
```

```text
Beacon online
```

The default command `cat /beacon.txt` ran in `/srv`. Read the settings back to see them all:

```sh
podman image inspect localhost/beacon:1.0 \
  --format '{{.Config.Cmd}} {{.Config.Env}} {{.Config.WorkingDir}}'
```

```text
[cat /beacon.txt] [PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin BEACON_MODE=orbit] /srv
```

## A shell script as a build recipe

Typing commands one by one is good for trying things out. To build the same image again, put the commands in a shell script. Save this as `~/build-beacon.sh`:

```sh
#!/usr/bin/env bash
set -euo pipefail
buildah from --name beacon-build docker.io/library/busybox:1.37.0
buildah run beacon-build -- sh -c 'echo "Beacon 1.1 online" > /beacon.txt'
buildah config --cmd '["cat", "/beacon.txt"]' beacon-build
buildah commit beacon-build beacon:1.1
buildah rm beacon-build
```

Run it and start the new image:

```sh
bash ~/build-beacon.sh
podman run --rm localhost/beacon:1.1
```

```text
Beacon 1.1 online
```

`set -euo pipefail` stops the script at the first failing command. A script can do things a Containerfile cannot, such as use shell loops, read values from other tools or decide which steps to run. A Containerfile is easier for others to read, and other tools can build it. Buildah builds Containerfiles too: `buildah build` reads a Containerfile, the same as `podman build`, which uses Buildah underneath.

## Common pitfalls

> [!WARNING]
> - `buildah commit` does not remove the working container. Run `buildah rm` when you are done, or `buildah rm --all`.
> - A change after the commit stays in the working container. Commit again to keep it in an image.
> - `--cmd cat /beacon.txt` without quotes passes only `cat` to `--cmd`, and Buildah reads `/beacon.txt` as the container name. Quote the whole JSON array.
> - A script that stops halfway leaves its working container behind. Run `buildah containers` and remove it before you run the script again with the same `--name`.
