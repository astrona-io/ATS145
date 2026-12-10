---
title: Terminal walkthrough
order: 10
summary: Write a .containerignore and a Containerfile with a build argument, then build the image once with --build-arg and --squash.
---
# Build A Lean, Versioned Web Image — Solution

You solve this lab with two small files and one `podman build` command. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

List the folder and the base image:

```sh
ls -a ~/bridge-145 ~/bridge-145/drafts
podman images
```

The folder holds `index.html`, `build.log` and the folder `drafts` with `next.html`. There is no `Containerfile` and no image `localhost/bridge-145` yet, so every check fails.

## Step 2: keep files out of the build context (check `context-filtered`)

Save this as `~/bridge-145/.containerignore`:

```text
drafts/
*.log
Containerfile
.containerignore
```

`COPY .` copies everything that the build context sends, so these four lines keep the drafts, the log and the two build files out of the image.

## Step 3: write the Containerfile with a build argument (check `version-set`)

Save this as `~/bridge-145/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
ARG VERSION=1.0
LABEL org.opencontainers.image.version=$VERSION
RUN echo "$VERSION" > /usr/share/nginx/html/version.txt
COPY . /usr/share/nginx/html/
```

`ARG VERSION=1.0` declares the build argument with the default `1.0`. The build in the next step sets it to `3.0`.

## Step 4: build one squashed image (check `one-new-layer`)

Build the image with the version and with `--squash`, which merges the new layers of this build into one:

```sh
cd ~/bridge-145
podman build --squash --build-arg VERSION=3.0 -t bridge-145:3.0 .
```

The build ends with `Successfully tagged localhost/bridge-145:3.0`. Before that line, a squashed build prints `Copying blob` lines while Podman writes the merged layer. Then check the result:

```sh
podman run --rm localhost/bridge-145:3.0 ls -a /usr/share/nginx/html
podman run --rm localhost/bridge-145:3.0 cat /usr/share/nginx/html/version.txt
podman image inspect localhost/bridge-145:3.0 --format '{{index .Labels "org.opencontainers.image.version"}}'
podman image inspect docker.io/library/nginx:1.30.8-alpine --format '{{len .RootFS.Layers}}'
podman image inspect localhost/bridge-145:3.0 --format '{{len .RootFS.Layers}}'
```

The folder in the image lists only `50x.html`, `index.html` and `version.txt`. The version file and the label both say `3.0`. The image has one layer more than the base image (`9` against `8`). All three checks pass.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
