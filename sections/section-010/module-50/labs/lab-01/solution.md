---
title: Terminal walkthrough
order: 10
summary: Write the page and a FROM scratch Containerfile, build the manifest list for two platforms and push it with every image.
---
# Build And Push A Multi-Architecture Image — Solution

You solve this lab with two small files and two Podman commands. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Check the architecture of the machine, your images and the empty registry:

```sh
uname -m
podman images
curl http://localhost:5000/v2/_catalog
```

`uname -m` prints `x86_64`. Your store holds only `busybox`, and the registry lists no repositories yet. Every check fails at this point.

## Step 2: write the page and the Containerfile (check `pages-files`)

Create the folder:

```sh
mkdir -p ~/pages-145
cd ~/pages-145
```

Save this as `~/pages-145/index.html`:

```html
<h1>Pages 145 online</h1>
```

Save this as `~/pages-145/Containerfile`:

```dockerfile
FROM scratch
COPY index.html /index.html
```

The Containerfile has no `RUN` step, so it builds for any platform without emulation. The check `pages-files` passes.

## Step 3: build the manifest list (check `manifest-list`)

Build one image per platform and collect both in the list:

```sh
podman build --platform linux/amd64,linux/arm64 --manifest localhost/pages-145:1.0 .
```

Each line of the output starts with `[linux/amd64]` or `[linux/arm64]`, and the two builds can mix their lines. Check the platforms in the list and read the page from it:

```sh
podman manifest inspect localhost/pages-145:1.0 | grep architecture
podman run --rm --mount type=image,source=localhost/pages-145:1.0,destination=/pages docker.io/library/busybox:1.37.0 cat /pages/index.html
```

The list shows `"architecture": "amd64"` and `"architecture": "arm64"`, and the container prints `<h1>Pages 145 online</h1>`. The check `manifest-list` passes.

## Step 4: push the list with both images (check `manifest-pushed`)

```sh
podman manifest push --all localhost/pages-145:1.0 localhost:5000/pages-145:1.0
curl -s -H 'Accept: application/vnd.oci.image.index.v1+json' http://localhost:5000/v2/pages-145/manifests/1.0
```

The push copies two images, then ends with `Writing manifest list to image destination` and `Storing list signatures`. The registry answers with the index, whose `mediaType` is `application/vnd.oci.image.index.v1+json`, with one entry for `amd64` and one for `arm64`. The check `manifest-pushed` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
