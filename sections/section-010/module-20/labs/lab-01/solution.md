---
title: Terminal walkthrough
order: 10
summary: Write a two-stage Containerfile, build the build stage with --target, build the final image and run it on port 8145.
---
# Build A Two-Stage Web Image — Solution

You solve this lab with one Containerfile, two builds and one container. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Check the two base images and the status file:

```sh
podman images
cat ~/bridge-145/status.txt
```

The file holds the lines `Bridge 145 online` and `Deck sensors green`. There is no Containerfile and no `bridge-145` image yet, so every check fails at this point.

## Step 2: write the Containerfile and build the build stage (check `build-stage`)

Save this as `~/bridge-145/Containerfile`:

```dockerfile
FROM docker.io/library/busybox:1.37.0 AS build
WORKDIR /src
COPY status.txt .
RUN mkdir /out && sed "s|.*|<p>&</p>|" status.txt > /out/index.html

FROM docker.io/library/nginx:1.30.8-alpine
COPY --from=build /out/index.html /usr/share/nginx/html/index.html
```

Build only the first stage:

```sh
cd ~/bridge-145
podman build --target build -t bridge-145-build:2.0 .
podman run --rm localhost/bridge-145-build:2.0 cat /out/index.html
```

The build runs the four steps of the `build` stage and ends with `Successfully tagged localhost/bridge-145-build:2.0`. The container prints `<p>Bridge 145 online</p>` and `<p>Deck sensors green</p>`. The check `build-stage` passes.

## Step 3: build the final image (check `final-image`)

```sh
podman build -t bridge-145:2.0 .
podman run --rm localhost/bridge-145:2.0 cat /usr/share/nginx/html/index.html
```

The steps of the first stage say `Using cache`, the second stage copies the page, and the build ends with `Successfully tagged localhost/bridge-145:2.0`. The container prints the same two `<p>` lines. The check `final-image` passes.

## Step 4: check that no build files are left (check `no-build-files`)

```sh
podman run --rm localhost/bridge-145:2.0 ls /src /out
```

`ls` reports `No such file or directory` for both folders, because the final stage copied only one file. The check `no-build-files` passes.

## Step 5: run the web server (check `page-served`)

```sh
podman run -d --name bridge-145 -p 8145:80 localhost/bridge-145:2.0
curl http://localhost:8145/
```

`curl` prints the two `<p>` lines. The check `page-served` passes.

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
