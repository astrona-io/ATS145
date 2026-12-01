---
title: Terminal walkthrough
order: 10
summary: Write the page and a two-line Containerfile, build the image, give it the registry name and push it.
---
# Build And Push Your Own Web Image — Solution

You solve this lab with two small files and three Podman commands. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Check the base image and the empty registry:

```sh
podman images
curl http://localhost:5000/v2/_catalog
```

The registry lists no repositories yet. Every check fails at this point.

## Step 2: write the page and the Containerfile

Create the folder:

```sh
mkdir -p ~/bridge-145
cd ~/bridge-145
```

Save this as `~/bridge-145/index.html`:

```html
<h1>Bridge 145 online</h1>
```

Save this as `~/bridge-145/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
COPY index.html /usr/share/nginx/html/index.html
```

## Step 3: build the image (check `image-built`)

```sh
podman build -t bridge-145:1.0 .
podman run --rm localhost/bridge-145:1.0 cat /usr/share/nginx/html/index.html
```

The build ends with `Successfully tagged localhost/bridge-145:1.0`, and the container prints `<h1>Bridge 145 online</h1>`. The check `image-built` passes.

## Step 4: add the registry name (check `image-tagged`)

```sh
podman tag localhost/bridge-145:1.0 localhost:5000/bridge-145:1.0
podman images
```

Both names show the same image ID. The check `image-tagged` passes.

## Step 5: push the image (check `image-pushed`)

```sh
podman push localhost:5000/bridge-145:1.0
curl http://localhost:5000/v2/bridge-145/tags/list
```

The push ends with `Writing manifest to image destination`, and the registry answers `{"name":"bridge-145","tags":["1.0"]}`. The check `image-pushed` passes.

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
