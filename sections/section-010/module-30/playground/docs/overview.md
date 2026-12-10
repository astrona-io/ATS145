---
learning_objectives:
- Use the build cache, .containerignore, build arguments, --squash and build secrets to build small images
---
# Playground Guide: Build Cache, .containerignore And Smaller Images

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are in your store. Keep this shell open while you work through the pages of the module.

## Watch the build cache

Save this as `~/bridge/index.html`:

```html
<h1>Bridge online</h1>
```

Save this as `~/bridge/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
RUN echo "built on $(date +%F)" > /usr/share/nginx/html/built.txt
COPY index.html /usr/share/nginx/html/index.html
```

Build it twice and look for `Using cache` in the second build:

```sh
cd ~/bridge
podman build -t bridge:1.0 .
podman build -t bridge:1.0 .
podman history localhost/bridge:1.0
```

Change `index.html` and build again: the `RUN` step comes from the cache and only `COPY` runs.

## Filter the build context and pass a version

Create a page, a drafts folder and a log file:

```sh
mkdir -p ~/site/drafts
cd ~/site
echo '<h1>Beacon online</h1>' > index.html
echo '<h1>Not ready</h1>' > drafts/next.html
echo 'build ok' > build.log
```

Save this as `~/site/.containerignore`:

```text
drafts/
*.log
Containerfile
.containerignore
```

Save this as `~/site/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
ARG VERSION=1.0
LABEL org.opencontainers.image.version=$VERSION
RUN echo "$VERSION" > /usr/share/nginx/html/version.txt
COPY . /usr/share/nginx/html/
```

Build version 2.0 and check what reached the image:

```sh
podman build --build-arg VERSION=2.0 -t site:2.0 .
podman run --rm localhost/site:2.0 ls -a /usr/share/nginx/html
podman image inspect localhost/site:2.0 --format '{{index .Labels "org.opencontainers.image.version"}}'
```

## Squash the new layers

Compare the layer counts of the base image, the normal build and a squashed build:

```sh
podman build --squash --build-arg VERSION=3.0 -t site:3.0 .
podman image inspect docker.io/library/nginx:1.30.8-alpine --format '{{len .RootFS.Layers}}'
podman image inspect localhost/site:2.0 --format '{{len .RootFS.Layers}}'
podman image inspect localhost/site:3.0 --format '{{len .RootFS.Layers}}'
```

## Pass a build secret

Save this as `~/cargo/token.txt`:

```text
token-145
```

Save this as `~/cargo/Containerfile`:

```dockerfile
FROM docker.io/library/busybox:1.37.0
RUN --mount=type=secret,id=token wc -c < /run/secrets/token > /token-size.txt
```

Build it and check that only the length reached the image:

```sh
cd ~/cargo
podman build --secret id=token,src=token.txt -t cargo:secret .
podman run --rm localhost/cargo:secret cat /token-size.txt
podman history --format '{{.CreatedBy}}' localhost/cargo:secret
```

## Common pitfalls

> [!WARNING]
> - A `COPY` of often-changed files near the top makes every later step run again.
> - `.containerignore` must sit next to the Containerfile, at the top of the build context.
> - Build argument values show in `podman history`; pass secrets with `--secret`.
