# Summary

Each `RUN` and `COPY` step adds a layer to an image. Podman keeps the result of each step in the build cache and reuses it, printing `Using cache`, when the step is the same and every step before it came from the cache. Once one step runs again, every step after it runs again too, so steps that rarely change belong at the top and your own files at the bottom. `--no-cache` runs every step again, and `podman history` lists the layers of an image with the step that made each one.

A `.containerignore` file at the top of the build context keeps paths out of the build, so `COPY .` copies only what the image needs. `ARG` declares a build argument with a default value, and `--build-arg` sets it for one build. Build argument values show in `podman history`, so they must never hold a password.

A file deleted in a later step still takes space in the layer that added it, so create and remove temporary files in one `RUN` step. `--squash` merges the new layers of a build into one and keeps the base layers. `--squash-all` merges every layer into one. A build secret, passed with `--secret` and read through `RUN --mount=type=secret`, reaches one step without being stored in the image.

Key facts to remember:

- The order of the instructions decides how much of the cache a build can reuse.
- Listing `Containerfile` in `.containerignore` keeps it out of the image but not out of the build.
- `ARG` lasts only for the build; `ENV` stays in the image.
- `--squash` keeps the base layers shared; `--squash-all` does not.

<!-- astrona:playground:destroy -->
