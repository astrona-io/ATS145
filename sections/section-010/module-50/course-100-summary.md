# Summary

A CPU architecture is the instruction set of a processor, such as `amd64` (`x86_64`) or `arm64` (`aarch64`). An image records the architecture its programs were built for, and Podman names it together with the operating system as a platform, for example `linux/amd64`. An image built for one platform does not run on a machine of another.

A manifest list, called an image index by the Open Container Initiative, is a JSON document that points to one image manifest per platform. When a machine pulls or runs the list name, the client on that machine picks the entry for its own platform. `podman image inspect` on a list name therefore shows only the image for the machine it runs on; `podman manifest inspect` shows the whole list.

`podman build --platform linux/amd64,linux/arm64 --manifest name .` builds one image per platform and adds them all to the list. Without emulation, a cross-platform build works only for steps that start no programs, such as `FROM scratch` with `COPY`. A `RUN` step for a foreign architecture needs QEMU user-mode emulation or a native build machine. A data image built from `scratch` holds files and no programs, so you read it with `--mount type=image` instead of `podman run`.

`podman manifest create` makes an empty list, `podman manifest add` adds an image from a registry or, with the `containers-storage:` prefix, from your store, and `podman manifest rm` removes the list but keeps the images. `podman manifest exists` exits with `0` only for a manifest list. `podman manifest push --all` uploads every image of the list and then the list itself.

Key facts to remember:

- A plain `podman push` of a list name uploads only the image for your own platform.
- `skopeo inspect --raw` and `curl` with `Accept: application/vnd.oci.image.index.v1+json` read the index a registry stores.
- Images of one data list share the same layer; only their configs differ.

<!-- astrona:playground:destroy -->
