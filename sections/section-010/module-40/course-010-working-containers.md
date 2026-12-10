# Working Containers

A Containerfile describes a whole build in one file, and `podman build` runs all of it at once. Sometimes you want to work step by step instead: try a command, look at the result, then decide on the next step. Buildah gives you that. Its commands work on a working container, and you change that container one command at a time until it holds what the image needs.

## Create a working container

Buildah is a command line tool that builds container images. It does not run long-lived containers; that is the job of Podman. Every Buildah build starts with `buildah from`, which takes a base image and creates a working container from it. A working container is a container that Buildah keeps in the store only so you can change its file system. No program runs in it.

Create one from `busybox`:

```sh
buildah from docker.io/library/busybox:1.37.0
```

```text
busybox-working-container
```

Buildah prints the name of the new working container. It builds the name from the image name and `-working-container`. With `--name`, you choose the name yourself, for example `buildah from --name beacon-build docker.io/library/busybox:1.37.0`. The image was already in your store, so Buildah did not download it.

## List working containers

`buildah containers` lists the working containers in your store:

```sh
buildah containers
```

```text
CONTAINER ID  BUILDER  IMAGE ID     IMAGE NAME                       CONTAINER NAME
c4e5cf14c743     *     ad4f11f7c85f docker.io/library/busybox:1.37.0 busybox-working-container
```

The IDs differ on your machine. The star in the `BUILDER` column marks a container that Buildah made.

Buildah and rootless Podman share one store, `~/.local/share/containers/storage`. Podman therefore knows about the working container too, but it does not manage it. `podman ps --all` does not show it; `podman ps --all --external` does, because `--external` adds containers that another tool, such as Buildah, created in the same store.

## Run a command in the working container

`buildah run` runs one command inside the working container. It works like a `RUN` line in a Containerfile: whatever the command changes in the file system stays in the working container. Put `--` before the command, so Buildah does not read the command's own options as its own:

```sh
buildah run busybox-working-container -- sh -c 'echo "Beacon online" > /beacon.txt'
buildah run busybox-working-container -- cat /beacon.txt
```

```text
Beacon online
```

The first command wrote `/beacon.txt` and printed nothing. The second command read the file back. Both ran as root inside the working container. On your machine, that root user is your own user `student`, because Buildah runs rootless in a user namespace, a Linux feature that maps the root user of the container to a normal user on the host.

## Copy a file into the working container

`buildah copy` copies a file or folder from your machine into the working container, like a `COPY` line. Write a small settings file, copy it in and read it back:

```sh
echo 'mode=orbit' > ~/beacon.conf
buildah copy busybox-working-container ~/beacon.conf /etc/beacon.conf
buildah run busybox-working-container -- cat /etc/beacon.conf
```

`buildah copy` first prints a long checksum of the content it copied, which is different on every machine. The output then ends with this line:

```text
mode=orbit
```

The line `mode=orbit` comes from `cat` inside the working container. Unlike `COPY` in a Containerfile, `buildah copy` reads from any path on your machine, not only from a build context.

![Diagram: buildah from creates busybox-working-container from the image busybox:1.37.0; buildah run writes /beacon.txt and buildah copy adds /etc/beacon.conf from the home folder of student; buildah commit later saves the working container as the image localhost/beacon:1.0](images/working-container.svg)

The drawing shows how each command changes the working container, and that only `buildah commit` turns it into an image.

You now have a working container that holds two new files. It is not an image yet: `podman images` does not list it, and no other machine can use it. The image settings, such as the default command, are still the ones from `busybox`.

## Common pitfalls

> [!WARNING]
> - Forgetting `--` in `buildah run` makes Buildah read options such as `-c` as its own, and the command fails.
> - `sudo buildah from` creates the working container in root's store. Work as `student`, without `sudo`.
> - `buildah run` needs the program in the image. `busybox` has `sh`, `echo` and `cat`; an image without a shell cannot run `sh -c`.
