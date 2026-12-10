# tmpfs And Image Mounts

Volumes and bind mounts keep data on disk. Two other mount types serve different needs. A tmpfs mount is a file system that lives in memory, so its files are fast to use and gone when the container stops. An image mount puts the files of an image into a container, so content travels the same way as programs: as an image with a name and a tag.

## A tmpfs mount

`--tmpfs` takes the path in the container and, after a colon, mount options. The option `size` limits how much memory the mount may use:

```sh
podman run -d --name scratch --tmpfs /cache:size=16m docker.io/library/busybox:1.37.0 sleep 600
podman exec scratch df -h /cache
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                    16.0M         0     16.0M   0% /cache
```

Write a file, restart the container and look again:

```sh
podman exec scratch sh -c 'echo temp > /cache/note.txt; ls /cache'
podman restart -t0 scratch
podman exec scratch ls /cache
```

```text
note.txt
```

The first `ls` prints `note.txt`. The second prints nothing: the restart stopped the container, and the memory of the mount was freed. Use a tmpfs for files a program needs only while it runs, such as a cache or temporary files, or for data that should never be written to disk.

Without `size`, the mount may grow to half of the machine's memory. The size you see depends on your machine:

```sh
podman run --rm --tmpfs /cache docker.io/library/busybox:1.37.0 df -h /cache
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                    10.9G         0     10.9G   0% /cache
```

A program that fills such a mount uses up the memory of the whole machine, so always set a size.

## Where Podman records a tmpfs

`podman inspect` does not list a tmpfs under `Mounts`. It lists it under `HostConfig.Tmpfs`:

```sh
podman inspect scratch --format '{{json .HostConfig.Tmpfs}}'
podman inspect scratch --format '{{json .Mounts}}'
```

```text
{"/cache":"size=16m,rprivate,nosuid,nodev,tmpcopyup"}
[]
```

Podman added default options next to `size`. `nosuid` and `nodev` stop programs in the mount from gaining extra rights or acting as devices. `tmpcopyup` copies any files the image has at that path into the new mount. Remove the container when you are done:

```sh
podman rm -f -t0 scratch
```

The long form `--mount type=tmpfs,destination=/cache,tmpfs-size=16m` creates the same mount. `--tmpfs` is shorter, so this course uses it.

## An image mount

An image does not have to hold a program. You can build an image that holds only files, such as the pages of a web site. Such an image starts `FROM scratch`, which means from nothing at all:

```sh
mkdir -p ~/pages && cd ~/pages
echo '<h1>Pages online</h1>' > index.html
```

Save this as `~/pages/Containerfile`:

```dockerfile
FROM scratch
COPY index.html /index.html
```

Build it:

```sh
podman build -t pages:1.0 .
```

```text
STEP 1/2: FROM scratch
STEP 2/2: COPY index.html /index.html
COMMIT pages:1.0
--> 4e4c433d4af9
Successfully tagged localhost/pages:1.0
4e4c433d4af99ceb0017cc6ad7d9c7438d2de5beb6f4de5bcdbc9c6f295320f9
```

This image cannot run by itself, because it has no program. `--mount type=image` puts its files into another container. `source` names the image and `destination` the path in the container:

```sh
podman run -d --name site -p 8080:80 \
  --mount type=image,source=localhost/pages:1.0,destination=/usr/share/nginx/html \
  docker.io/library/nginx:1.30.8-alpine
curl http://localhost:8080
```

```text
<h1>Pages online</h1>
```

`nginx` serves the page from the image. To publish new pages, you build a new tag, such as `pages:1.1`, and run the container again with that tag. The web server image stays the same.

![Diagram: three mount types side by side; a named volume keeps files on disk in the store and outlives the container; a tmpfs keeps files in memory and loses them when the container stops; an image mount shows the files of an image read-only](images/mount-types.svg)

## An image mount is read-only

Try to write into the mount:

```sh
podman exec site touch /usr/share/nginx/html/new.html
```

```text
touch: /usr/share/nginx/html/new.html: Read-only file system
```

`podman inspect` lists the image mount with the type `image` and `RW` set to `false`:

```sh
podman inspect site --format '{{range .Mounts}}{{.Type}} {{.Source}} {{.Destination}} {{.RW}}{{"\n"}}{{end}}'
```

```text
image localhost/pages:1.0 /usr/share/nginx/html false
```

With `rw=true` in the `--mount` options, the container may write there. The changes go into a layer of that container and never into the image, so they are lost when you remove it. Remove the container when you are done:

```sh
podman rm -f -t0 site
```

`podman rmi` does not stop you from removing an image that an image mount still uses. Removing the container afterwards then prints errors such as `image not known`. Remove the container before you remove the image.

## Common pitfalls

> [!WARNING]
> - `-v pages:/usr/share/nginx/html` does not mount the image `pages`. It creates an empty named volume with that name.
> - A tmpfs without `size` can use half of the machine's memory.
> - Everything in a tmpfs is gone when the container stops or restarts.
> - A tmpfs shows up under `HostConfig.Tmpfs` in `podman inspect`, not under `Mounts`.
> - An image mount is read-only. Changes made with `rw=true` are lost with the container.
