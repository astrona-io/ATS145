# Layers And The Build Cache

You change one line of a web page and build the image again. If the build ran every step again, a long `RUN` step that installs software would run again too, for nothing. Podman avoids this with the build cache: it keeps the result of each step and reuses it when the step and its input did not change.

## Each step is a layer

An image is a stack of layers. A layer is a set of file changes, such as a file that was added. `FROM` gives the build the layers of the base image. Each `RUN` and `COPY` step then adds one new layer on top. Instructions such as `ARG` and `LABEL` change only the image settings and add no layer.

Create a folder for a small web image and move into it:

```sh
mkdir -p ~/bridge
cd ~/bridge
```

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

The `RUN` step stands in for a slow step, such as installing software. Build it:

```sh
podman build -t bridge:1.0 .
```

Then check the result. Each step prints its number, and each new layer prints its short ID after `-->`:

```text
STEP 1/3: FROM docker.io/library/nginx:1.30.8-alpine
STEP 2/3: RUN echo "built on $(date +%F)" > /usr/share/nginx/html/built.txt
--> c9b9ca4f46eb
STEP 3/3: COPY index.html /usr/share/nginx/html/index.html
COMMIT bridge:1.0
--> 19d098ee00e7
Successfully tagged localhost/bridge:1.0
```

The IDs on your machine are different.

## The cache at work

Build the same files again:

```sh
podman build -t bridge:1.0 .
```

This time each step prints `Using cache` and the ID of the layer it reuses. Nothing runs:

```text
STEP 2/3: RUN echo "built on $(date +%F)" > /usr/share/nginx/html/built.txt
--> Using cache c9b9ca4f46eb...
--> c9b9ca4f46eb
STEP 3/3: COPY index.html /usr/share/nginx/html/index.html
--> Using cache 19d098ee00e7...
```

Podman reuses a step when the step before it came from the cache and the step itself is the same. For `RUN`, the same means the same command text. For `COPY`, it means the same files with the same content.

Now change the page. Save this as `~/bridge/index.html`:

```html
<h1>Bridge online, version 1.1</h1>
```

Build it:

```sh
podman build -t bridge:1.1 .
```

Then check the result. Step 2 still prints `Using cache`, but step 3 has no such line and prints a new ID, because the file it copies changed:

```text
STEP 2/3: RUN echo "built on $(date +%F)" > /usr/share/nginx/html/built.txt
--> Using cache c9b9ca4f46eb...
--> c9b9ca4f46eb
STEP 3/3: COPY index.html /usr/share/nginx/html/index.html
COMMIT bridge:1.1
--> c33551d864e2
```

![Diagram: on the second build the FROM and RUN steps are reused from the cache; the COPY step copies the changed index.html and runs again, so only the top layer is new](images/build-cache.svg)

## Order the instructions for the cache

Once one step runs again, every step after it runs again too, because each layer sits on top of the one before. So the order of the instructions matters. Put the steps that rarely change, such as installing software, first. Put the files you change often, such as your own pages or code, last.

If the `COPY` line came before the `RUN` line, every change to `index.html` would make both steps run again, and neither would print `Using cache`.

## Build without the cache

The cache only compares the command text, not what the command does. A `RUN` step that downloads the newest version of a file keeps its old result as long as the line stays the same. To run every step again, add `--no-cache`:

```sh
podman build --no-cache -t bridge:1.1 .
```

No step prints `Using cache`, and every new layer gets a new ID.

## Read the layers of an image

`podman history` lists the layers of an image, newest first, with the step that made each one and its size:

```sh
podman history localhost/bridge:1.1
```

```text
ID            CREATED                 CREATED BY                                     SIZE        COMMENT
657e7895d83a  Less than a second ago  /bin/sh -c #(nop) COPY file:95a17e0f8e0164...  4.1kB
2b9af5ddc19d  Less than a second ago  /bin/sh -c echo "built on $(date +%F)" > /...  4.1kB       FROM docker.io/library/nginx:1.30.8-alpine
1d470c503b92  2 weeks ago             RUN /bin/sh -c set -x     && apkArch="$(ca...  49.4MB      buildkit.dockerfile.v0
```

The list goes on with the layers of the base image. The top two lines are the two steps of your Containerfile.

## Common pitfalls

> [!WARNING]
> - A `COPY` of your own files near the top makes every later step run again on each change. Copy those files as late as you can.
> - The cache does not know when a download changed. Use `--no-cache` when a `RUN` step must fetch the newest version.
> - `Using cache` needs the same command text. Even an extra space in a `RUN` line makes the step run again.
