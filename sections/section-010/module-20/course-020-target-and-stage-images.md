# Target A Stage And Copy From Images

A multi-stage build gives you one named image, but Buildah also produced an image for every stage before the last one. Those images stay in your store without a name, and you may want to keep one of them on purpose. This part shows where the stage images go, how to build a single stage with `--target`, how to copy a file straight out of another image and how to clean up afterwards.

The commands use the folder `~/bridge` with the file `status.txt` and this two-stage Containerfile, built once with `podman build -t bridge:2.0 .`:

```dockerfile
FROM docker.io/library/busybox:1.37.0 AS build
WORKDIR /src
COPY status.txt .
RUN mkdir /out && sed "s|.*|<p>&</p>|" status.txt > /out/index.html && date > build.log

FROM docker.io/library/nginx:1.30.8-alpine
COPY --from=build /out/index.html /usr/share/nginx/html/index.html
```

## The images a build leaves behind

Every step of a build that changes the file system produces an image. Buildah keeps these images as a build cache: a later build with the same step and the same files reuses them instead of running the step again. For a multi-stage build, this means the finished `build` stage stays in your store as well.

List your images:

```sh
podman images
```

```text
REPOSITORY                           TAG                IMAGE ID      CREATED                 SIZE
<none>                               <none>             425b08cc9649  2 seconds ago           4.35 MB
```

The output is shortened to the header and the new row. The row with `<none>` as repository and tag is the result of the `build` stage. An image without any name is called a dangling image. Plain `podman images` shows the dangling images, and `podman images -a` also shows the images of the single steps inside a stage, such as the `WORKDIR` and `COPY` steps.

![Diagram: one podman build makes the named image localhost/bridge:2.0, a dangling image for the build stage and hidden step images that only podman images -a lists](images/stage-images.svg)

The drawing shows what one build leaves in your store. Only the last stage gets the name you gave with `-t`.

## Build only one stage with --target

The `--target` option of `podman build` stops the build after the stage with that name. Podman builds that stage, and any stage it needs, and gives the result the name from `-t`. This is useful to look inside a build stage while you write it, or to make an image with the build tools for tests.

Build only the `build` stage:

```sh
podman build --target build -t bridge-build:2.0 .
```

```text
STEP 1/4: FROM docker.io/library/busybox:1.37.0 AS build
STEP 2/4: WORKDIR /src
--> Using cache a132ed3811e33b42bb80fde86d0a1d1b07bd199d02495949b9d49745059ddfe9
--> a132ed3811e3
STEP 3/4: COPY status.txt .
--> Using cache f0018b9e88e3b612626f56a21772b5f47cde33d2efce09d73ba0cd2e6a21b710
--> f0018b9e88e3
STEP 4/4: RUN mkdir /out && sed "s|.*|<p>&</p>|" status.txt > /out/index.html && date > build.log
--> Using cache f1316465fe480d1cc4128858bee708ac5d76adfa02a3be8c9a0d23a12eeba3e1
COMMIT bridge-build:2.0
--> f1316465fe48
Successfully tagged localhost/bridge-build:2.0
f1316465fe480d1cc4128858bee708ac5d76adfa02a3be8c9a0d23a12eeba3e1
```

The output has no `[1/2]` prefix, because the build now has only the one stage it needs. Every step says `Using cache`, so Buildah ran nothing again. It gave the image it had already made for the `build` stage the name `localhost/bridge-build:2.0`. On your machine, the new named image has the same ID as the dangling image from the full build, and the `<none>` row is gone from `podman images`. The IDs on this page come from two different test runs, so they do not match each other.

Then check the result. This image is a `busybox` image, and it still has every file of the build stage:

```sh
podman run --rm localhost/bridge-build:2.0 ls /src /out
```

```text
/out:
index.html

/src:
build.log
status.txt
```

Here you see `build.log` and `status.txt`, which the final image `localhost/bridge:2.0` does not have.

## Copy a file from another image

`COPY --from` accepts an image name as well as a stage name. When no stage in the Containerfile has that name, Buildah reads the file from the image with that name, and pulls the image first if it is not in your store. This lets one Containerfile reuse a file from an image that another build already made.

Create a second folder:

```sh
mkdir -p ~/reuse
cd ~/reuse
```

Save this as `~/reuse/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
COPY --from=localhost/bridge-build:2.0 /out/index.html /usr/share/nginx/html/status.html
```

Build it:

```sh
podman build -t reuse:1.0 .
```

```text
STEP 1/2: FROM docker.io/library/nginx:1.30.8-alpine
STEP 2/2: COPY --from=localhost/bridge-build:2.0 /out/index.html /usr/share/nginx/html/status.html
COMMIT reuse:1.0
--> 381bc19216d5
Successfully tagged localhost/reuse:1.0
381bc19216d5b48b5fe8d396d3640a8172a50e9dfc1baa0fb2665ff85ac767c4
```

Then check the result:

```sh
podman run --rm localhost/reuse:1.0 cat /usr/share/nginx/html/status.html
```

```text
<p>Bridge online</p>
<p>Sensors green</p>
```

This Containerfile has only one stage, and the page came from the image `localhost/bridge-build:2.0`. Use the full image name with a tag, so Buildah does not look for the image in a registry.

## Clean up stage images

Dangling images take disk space and can pile up after many builds. You can remove them in two ways:

- `podman rmi <image ID>` removes one image. Use the ID from the `IMAGE ID` column.
- `podman image prune` removes every dangling image in your store after it asks you to confirm. It does not remove images that have a name or that a container uses.

> [!TIP]
> Give a build stage a name with `--target` and `-t` when you want to keep it. A named image is never dangling, so `podman image prune` leaves it alone.

When you remove a named image, Podman also removes the step images below it that no other image needs, and prints a `Deleted:` line for each one. Remove the images of this part:

```sh
podman rmi localhost/reuse:1.0 localhost/bridge-build:2.0
```

You can now build one stage on its own with `--target`, copy a file from any image with `COPY --from=<image>` and find and remove the images a multi-stage build leaves behind. Together with a two-stage Containerfile, these steps let you keep build tools out of the image you ship and still look inside the build stage when you need to.

## Common pitfalls

> [!WARNING]
> - `--target` takes a stage name from the Containerfile, not an image name. The image name still comes from `-t`.
> - An image built with `--target build` is the build stage. Do not run or push it as your application image.
> - A typo in the image name of `COPY --from` makes Podman try to pull that name from a registry, and the build fails. Write the full name of the local image, with `localhost/` and the tag.
> - `podman image prune` removes every dangling image, including ones from other builds. Look at `podman images` first.
