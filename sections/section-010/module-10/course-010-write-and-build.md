# Write And Build A Containerfile

You have a web page and you want it served by a web server in a container. You could start an `nginx` container and copy the page in by hand, but the page would be gone when the container is removed, and nobody else could run the same thing. An image solves this: you build the page into the image once, and every container made from it serves the page.

## The app

Start with the app itself: one HTML page in its own folder. Create the folder and move into it:

```sh
mkdir -p ~/bridge
cd ~/bridge
```

Save this as `~/bridge/index.html`:

```html
<h1>Bridge online</h1>
```

This folder is the build context: the folder whose files the build may copy into the image.

## The Containerfile

A Containerfile is a text file with one instruction per line. Podman runs the instructions in order, and each one adds a layer to the image. Two instructions are enough here:

- `FROM` names the base image to start from. Here it is the `nginx` web server image.
- `COPY` copies a file from the build context into the image.

Save this as `~/bridge/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
COPY index.html /usr/share/nginx/html/index.html
```

`/usr/share/nginx/html/` is the folder that `nginx` serves pages from. Other common instructions are `RUN` (run a command during the build, for example to install a package), `CMD` (the default command of the container) and `EXPOSE` (document the port the program listens on).

## Build the image

`podman build` reads the Containerfile in the build context and builds the image. The `-t` flag gives the image a name and a tag. The `.` at the end is the build context, the current folder:

```sh
podman build -t bridge:1.0 .
```

```text
STEP 1/2: FROM docker.io/library/nginx:1.30.8-alpine
STEP 2/2: COPY index.html /usr/share/nginx/html/index.html
COMMIT bridge:1.0
--> 239f71ef86f7
Successfully tagged localhost/bridge:1.0
239f71ef86f7994767436586f77c3e365b779bbe3499ac8f278086b0d23cb950
```

Each `STEP` line is one instruction. The base image was already in your store, so Podman did not download it. `COMMIT` saves the result as a new image, and the long number on the last line is its image ID; yours differs. Podman put `localhost/` in front of the name, because you gave no registry.

![Diagram: index.html and the Containerfile in ~/bridge form the build context; podman build takes the base image nginx:1.30.8-alpine, copies index.html on top and commits the image localhost/bridge:1.0](images/build-flow.svg)

The drawing shows how the build context and the base image become the new image.

`podman build` does not do the work alone. It uses the code of Buildah, a separate tool from the same project that only builds images. Both write to the same store, so an image built by either one shows up in `podman images`. `podman build` also reads a file called `Dockerfile` when no `Containerfile` exists, so build files written for Docker work as they are. With `-f`, you can name any file.

## Run your image

List the image, then run a container from it and read the page from inside the container:

```sh
podman images --format '{{.Repository}}:{{.Tag}}' localhost/bridge
podman run --rm localhost/bridge:1.0 cat /usr/share/nginx/html/index.html
```

```text
localhost/bridge:1.0
<h1>Bridge online</h1>
```

The page is part of the image now. Every container made from `localhost/bridge:1.0`, on any machine, serves the same page.

You wrote an app and a Containerfile and built your own image from them. The image is still only in your own store, so nobody else can pull it yet.

## Common pitfalls

> [!WARNING]
> - Do not forget the `.` at the end of `podman build`. It names the build context.
> - `COPY` can only copy files inside the build context. A path such as `../other/file` fails.
> - Change a file? Build again. A container keeps the image it was made from, so run a new container afterwards.
