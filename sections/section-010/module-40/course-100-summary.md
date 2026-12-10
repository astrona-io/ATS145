# Summary

Buildah builds images with one command per build step, with no Containerfile. Every build starts with a working container, a container that Buildah keeps only so you can change its file system.

- `buildah from` creates a working container from a base image and prints its name; without `--name`, the name is the image name followed by `-working-container`.
- `buildah containers` lists the working containers. Podman shares the store with Buildah and lists them with `podman ps --all --external`.
- `buildah run` runs a command inside the working container, like a `RUN` line. Put `--` before the command.
- `buildah copy` copies a file from your machine into the working container, like a `COPY` line.
- `buildah config` sets the image settings: `--cmd`, `--entrypoint`, `--port`, `--env`, `--label` and `--workingdir`.
- `buildah commit` saves the working container as an image; a name without a registry gets `localhost/` in front. `buildah images` lists the images.
- `buildah rm` removes a working container; the committed image stays.
- Podman runs the image at once, because Buildah and rootless Podman share one store.
- A shell script of Buildah commands is a build recipe that can use loops and other tools; `buildah build` reads a Containerfile instead.

<!-- astrona:playground:destroy -->
