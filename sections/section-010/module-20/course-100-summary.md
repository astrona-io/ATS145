# Summary

A multi-stage build splits one Containerfile into stages. Every `FROM` line starts a new stage with its own base image and its own file system, and `AS <name>` gives a stage a name. The last stage in the file becomes the image that gets the name from `-t`. Tools, source files and logs that only the build needs stay in the earlier stages, so the final image holds only its base image and the files you copy into it.

`COPY --from=<stage>` copies a path from the file system of an earlier stage into the current stage. The same option also accepts an image name: when no stage has that name, Buildah reads the file from the image and pulls it first if it is missing. Use the full name of a local image, with `localhost/` and the tag.

`podman build --target <stage>` stops the build after the named stage and gives that stage the name from `-t`. A full build leaves the finished earlier stages behind as dangling images, shown as `<none>` in `podman images`, and the images of single steps that only `podman images -a` lists. Buildah reuses them as a build cache. `podman rmi <image ID>` removes one of them, and `podman image prune` removes every dangling image.

Key facts to remember:

- Podman prints `[1/2]`, `[2/2]` and so on in front of the steps of each stage, and only the last stage ends with `COMMIT` and the image name.
- Run a command that should fail, such as `ls /src`, in the final image to prove the build files did not reach it.
- An image built with `--target` is the build stage, not your application image.

<!-- astrona:playground:destroy -->
