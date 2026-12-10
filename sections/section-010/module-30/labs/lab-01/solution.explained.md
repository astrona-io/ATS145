---
title: Why it works
order: 20
summary: How the build context, the build argument and the squashed layer fit together, and what each check looks at.
---
# Build A Lean, Versioned Web Image — Why It Works

This page explains what each file and flag does and how the grader sees the result.

## The build context and .containerignore

`podman build` reads the folder you name at the end of the command, here `.`, as the build context. Before the build starts, Podman reads `.containerignore` in that folder and leaves out every path that matches a line. `drafts/` matches the folder, `*.log` matches `build.log`, and the last two lines match the build files themselves. Podman still reads the `Containerfile` to run the build, but `COPY .` no longer copies it into the image.

## The build argument

`ARG VERSION=1.0` declares a variable that exists only during the build. `--build-arg VERSION=3.0` replaces the default. `LABEL` writes the value into the image configuration, where `podman image inspect` shows it, and the `RUN` step writes it into a file. A build argument is not a secret: `podman history` shows the value next to every `RUN` step that runs after the `ARG` line.

## The squashed layer

Without `--squash`, the `RUN` step and the `COPY` step each add one layer, so the image has two layers more than `nginx`. `--squash` merges all the layers that this build creates into one and keeps the layers of the base image as they are. `--squash-all` would merge the base layers too, and the image would no longer share any layer with `nginx`.

## How the checks look

- `context-filtered` reads `.containerignore` and the `Containerfile`, checks for a `COPY .` line, lists `/usr/share/nginx/html` inside the image and reads `index.html`.
- `version-set` looks for `ARG VERSION` in the `Containerfile`, reads the label with `podman image inspect` and reads `version.txt` inside the image.
- `one-new-layer` compares the layer list of the image with the layer list of `nginx`: the image must start with every base layer and add exactly one.
