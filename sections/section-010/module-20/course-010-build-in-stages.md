# Build In Stages

A Containerfile with one `FROM` line builds one image, and everything a `RUN` step leaves behind stays in it. When you need a tool only to produce a file, that tool and its leftovers end up in every container you start. This part shows how a multi-stage build keeps the tool in a separate stage and copies only the finished file into the image you ship.

## The problem with one stage

A stage is one part of a Containerfile that starts with a `FROM` line and ends just before the next `FROM` line. Each stage starts from its own base image and builds its own file system. A plain Containerfile has exactly one stage, so the image you get holds the base image, every file you copied and every file that a `RUN` step created.

Think of a status page that a script turns into HTML. The script, the source file and any log it writes are needed only while the page is made. If they stay in the image, the image is bigger and holds files that the web server never reads. A multi-stage build moves that work into a first stage that you throw away.

## Write a two-stage Containerfile

The example below makes a web page from a text file in a `busybox` stage and serves it from an `nginx` stage. Create the folder first:

```sh
mkdir -p ~/bridge
cd ~/bridge
```

Save this as `~/bridge/status.txt`:

```text
Bridge online
Sensors green
```

Save this as `~/bridge/Containerfile`:

```dockerfile
FROM docker.io/library/busybox:1.37.0 AS build
WORKDIR /src
COPY status.txt .
RUN mkdir /out && sed "s|.*|<p>&</p>|" status.txt > /out/index.html && date > build.log

FROM docker.io/library/nginx:1.30.8-alpine
COPY --from=build /out/index.html /usr/share/nginx/html/index.html
```

The file has two `FROM` lines, so it has two stages. These are the new parts:

- `AS build` gives the first stage the name `build`. A stage name is a label inside this one Containerfile; it is not an image name.
- `WORKDIR /src` sets the working folder for the next steps and creates it if it does not exist.
- The `RUN` step uses `sed`, the stream editor, to put `<p>` and `</p>` around every line of `status.txt` and writes the result to `/out/index.html`. It also writes a file `build.log` that only the build needs.
- `COPY --from=build` copies `/out/index.html` from the file system of the `build` stage instead of from the build context.

The last stage in the file is the one that becomes the image. Here that is the `nginx` stage, which gets exactly one file from the `build` stage and nothing else.

![Diagram: a busybox build stage turns status.txt into index.html, and only index.html is copied into the nginx stage that becomes the image](images/multi-stage-flow.svg)

The drawing shows the two stages. The `build` stage holds `/src/status.txt`, `/src/build.log` and `/out/index.html`, and only `/out/index.html` crosses into the final image.

## Build the image

Build it:

```sh
podman build -t bridge:2.0 .
```

```text
[1/2] STEP 1/4: FROM docker.io/library/busybox:1.37.0 AS build
[1/2] STEP 2/4: WORKDIR /src
--> a132ed3811e3
[1/2] STEP 3/4: COPY status.txt .
--> f0018b9e88e3
[1/2] STEP 4/4: RUN mkdir /out && sed "s|.*|<p>&</p>|" status.txt > /out/index.html && date > build.log
--> f1316465fe48
[2/2] STEP 1/2: FROM docker.io/library/nginx:1.30.8-alpine
[2/2] STEP 2/2: COPY --from=build /out/index.html /usr/share/nginx/html/index.html
[2/2] COMMIT bridge:2.0
--> 8648b5d65fef
Successfully tagged localhost/bridge:2.0
8648b5d65fef61ebdd553388a91798f7ad6fdb0846f7b8995794f948190500cd
```

Podman prints `[1/2]` in front of every step of the first stage and `[2/2]` in front of every step of the second. Each `-->` line shows the ID of the image that a step produced. Only the last stage ends with `COMMIT`, so only that image gets the name `localhost/bridge:2.0`. Your IDs will be different, because the build writes the current date into `build.log`.

Podman does this work through Buildah, the build library that `podman build` uses. Buildah runs the stages in order, keeps the file system of each finished stage until the build ends and reads from it when a later stage says `COPY --from`.

## Check what the image holds

Then check the result. First read the page from the final image:

```sh
podman run --rm localhost/bridge:2.0 cat /usr/share/nginx/html/index.html
```

```text
<p>Bridge online</p>
<p>Sensors green</p>
```

The page is there. Now look for the folder that the `build` stage used:

```sh
podman run --rm localhost/bridge:2.0 ls /src
```

```text
ls: /src: No such file or directory
```

The final image has no `/src` folder, so neither `status.txt` nor `build.log` reached it. The `sed` command ran in the `busybox` stage, and the `nginx` stage received only its output.

Compare the sizes of the new image and its base image:

```sh
podman images --format '{{.Repository}}:{{.Tag}} {{.Size}}' | grep -E 'bridge|nginx'
```

```text
localhost/bridge:2.0 69.2 MB
docker.io/library/nginx:1.30.8-alpine 69.2 MB
```

Both show 69.2 MB. The one small HTML file adds too little to change the rounded size, and none of the `busybox` stage is inside. With a real compiler in the first stage, this difference is often hundreds of megabytes.

> [!TIP]
> To prove that a build tool did not reach the final image, run a command that should fail inside it, for example `ls` on the folder the build stage used. An error such as `No such file or directory` is the result you want.

You now know how to write a Containerfile with two stages, name the first stage with `AS` and copy a file out of it with `COPY --from`. The final image holds only what its own stage built and copied. What happens to the `build` stage itself, and whether you can build or reuse it on its own, is still open.

## Common pitfalls

> [!WARNING]
> - The last `FROM` in the file decides what the image is. If you put the `busybox` stage last, the image is a `busybox` image without a web server.
> - `COPY --from=build` needs the exact stage name. A typo such as `--from=biuld` fails with `Error: COPY --from=biuld: no stage or image found with that name`, after Podman tries to pull an image with that name.
> - `COPY --from` copies a path from the other stage's file system, not from your folder. Use the full path the stage wrote, here `/out/index.html`.
> - Files that a `RUN` step writes stay in that stage. If the final stage needs a file, it must copy it with `COPY --from`.
