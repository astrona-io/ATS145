# Summary

A Containerfile lists the steps to build an image. `FROM` names the base image, `COPY` adds files from the build context, and `RUN`, `CMD` and `EXPOSE` install software, set the default command and document a port. `podman build -t name:tag .` builds the image from the Containerfile in the current folder, the build context. Podman puts `localhost/` in front of a name without a registry.

`podman build` uses the code of Buildah, and both tools write to the same store. Podman reads a `Containerfile` first and a `Dockerfile` when no `Containerfile` exists; `-f` names any other file.

`podman tag` gives an image a second name, often a name that starts with a registry such as `localhost:5000/`. `podman push` uploads the image, with every layer, its config and its manifest, to the registry in its name. A plain HTTP registry needs `insecure = true` in `registries.conf.d` or `--tls-verify=false`, and a public registry needs `podman login` first.

Key facts to remember:

- The `.` at the end of `podman build` is the build context, and `COPY` cannot reach outside it.
- Two names with the same image ID are one image.
- `curl http://<registry>/v2/<name>/tags/list` lists the tags a registry stores.

<!-- astrona:playground:destroy -->
