# Named Volumes

A container that writes a log file keeps that file in its own layer. Remove the container, and the log is gone. Run a new container from the same image, and it starts empty again. A named volume is a place for data that Podman manages and that does not belong to any one container.

## Create and list volumes

`podman volume create` makes an empty volume and prints its name:

```sh
podman volume create logbook
```

```text
logbook
```

`podman volume ls` lists your volumes:

```sh
podman volume ls
```

```text
DRIVER      VOLUME NAME
local       logbook
```

The driver `local` keeps the data in a folder of your own store. `podman volume inspect` shows where:

```sh
podman volume inspect logbook --format '{{.Mountpoint}}'
```

```text
/home/student/.local/share/containers/storage/volumes/logbook/_data
```

The folder is inside your rootless store, so it belongs to `student`. Root's volumes live in `/var/lib/containers/storage/volumes/` instead.

## Use a volume in a container

The `-v` flag mounts a volume into a container. The part before the colon is the volume name, the part after it is the folder inside the container:

```sh
podman run --rm -v logbook:/data docker.io/library/busybox:1.37.0 sh -c 'echo entry-1 >> /data/log.txt'
podman run --rm -v logbook:/data docker.io/library/busybox:1.37.0 cat /data/log.txt
```

```text
entry-1
```

The first container wrote a line and was removed. The second, new container read the line back, because it was in the volume and not in the container. If you name a volume in `-v` that does not exist yet, Podman creates it for you.

![Diagram: two containers, one after the other, mount the volume logbook at /data; the first writes log.txt, the second reads it; the volume lives in the store of student and stays after both containers are removed](images/named-volume.svg)

The drawing shows that the data lives in the volume, outside both containers.

`--mount type=volume,source=logbook,target=/data` does the same as `-v logbook:/data` in a longer, more explicit form. Some people prefer it because each part has a name.

## Remove volumes

`podman volume rm` removes a volume and all its data. It refuses while a container, even a stopped one, uses the volume:

```text
Error: volume logbook is being used by the following container(s): f4aa6d6ef69139d0a74541876e680dc47a62db68e115635e814427413a42a63b: volume is being used
```

Remove the container first, then the volume:

```sh
podman volume rm logbook
```

```text
logbook
```

`podman volume prune` removes every volume that no container uses. It asks before it deletes; check the list with `podman volume ls` first, because the data cannot be recovered.

A named volume keeps data apart from any container, so the data survives `podman rm` and can move from one container to the next. Podman stores the volume in your own store and refuses to remove it while a container uses it.

## Common pitfalls

> [!WARNING]
> - A typo in the volume name after `-v` does not fail: Podman creates a new, empty volume with the wrong name.
> - `podman rm -v` also removes anonymous volumes of the container. Named volumes stay.
> - `podman volume rm` and `podman volume prune` delete the data for good.
