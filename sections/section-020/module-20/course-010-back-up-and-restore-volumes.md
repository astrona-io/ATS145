# Back Up And Restore Volumes

A named volume is a folder that Podman manages inside your store. You could copy that folder by hand, but its path and file owners are details of the store. Podman gives you two commands instead. `podman volume export` writes the content of a volume into one tar archive. A tar archive is a single file that holds many files together with their names and permissions. `podman volume import` unpacks such an archive into a volume.

## Make a volume with data

Create a volume and write two lines into it:

```sh
podman volume create logbook
podman run --rm -v logbook:/data docker.io/library/busybox:1.37.0 \
  sh -c 'echo entry-1 >> /data/log.txt; echo entry-2 >> /data/log.txt'
```

## Export a volume to a file

Make a folder for your backups, then export the volume into it. The option `-o` names the output file:

```sh
mkdir -p ~/backup
podman volume export logbook -o ~/backup/logbook.tar
ls -l ~/backup
```

```text
total 4
-rw-r--r--. 1 student student 2048 Dec 10 08:26 logbook.tar
```

`tar -tvf` lists what is inside an archive without unpacking it:

```sh
tar -tvf ~/backup/logbook.tar
```

```text
-rw-r--r-- 0/0              16 2026-12-10 08:26 log.txt
```

The archive holds the files of the volume at its top level. It does not know the path `/data`, because that path belongs to the container, not to the volume. The owner `0/0` is root inside your user namespace, which is your own user on the host.

Without `-o`, `podman volume export` writes the archive to standard output, the stream a command prints to. That is useful when another command should process it. Here `gzip` compresses the archive on its way into the file:

```sh
podman volume export logbook | gzip > ~/backup/logbook.tar.gz
```

The help of `podman volume export` says that standard output must be redirected, so always give `-o` or send the output into a file or another command.

![Diagram: podman volume export writes the files of the volume logbook into the tar file ~/backup/logbook.tar; podman volume import unpacks that file into the volume logbook-copy, which must be created first](images/volume-backup.svg)

## Back up a volume that is in use

The export also works while a container is using the volume. Podman does not pause that container. If the container writes a file during the export, the archive can hold a half-written copy of it. For data that changes all the time, such as a database, stop the container first with `podman stop`, export, and start it again.

## Restore into a new volume

`podman volume import` takes the name of a volume and an archive. It does not create the volume:

```sh
podman volume import logbook-copy ~/backup/logbook.tar
```

```text
Error: no volume with name "logbook-copy" found: no such volume
```

Create the volume first, then import:

```sh
podman volume create logbook-copy
podman volume import logbook-copy ~/backup/logbook.tar
podman run --rm -v logbook-copy:/data docker.io/library/busybox:1.37.0 cat /data/log.txt
```

```text
entry-1
entry-2
```

The new volume holds the same files as the old one. Restoring into a new volume and reading the files back is the easiest way to test a backup before you need it.

The import also reads compressed archives such as `.tar.gz`, `.tar.xz` and `.tar.zst`. With `-` as the file name, it reads the archive from standard input:

```sh
podman volume import logbook-copy ~/backup/logbook.tar.gz
gunzip -c ~/backup/logbook.tar.gz | podman volume import logbook-copy -
```

## Restore into a volume that has files

An import unpacks the archive on top of what is already in the volume. Change `log.txt` and add a new file, then import again:

```sh
podman run --rm -v logbook-copy:/data docker.io/library/busybox:1.37.0 \
  sh -c 'echo changed > /data/log.txt; echo extra > /data/notes.txt'
podman volume import logbook-copy ~/backup/logbook.tar
podman run --rm -v logbook-copy:/data docker.io/library/busybox:1.37.0 \
  sh -c 'ls /data; cat /data/log.txt'
```

```text
log.txt
notes.txt
entry-1
entry-2
```

`log.txt` is back to the content of the backup, because the archive replaced it. `notes.txt` is still there, because the archive does not hold it, and the import never deletes files. To get an exact copy of the backup, import into a new, empty volume.

## Common pitfalls

> [!WARNING]
> - `podman volume import` fails on a volume that does not exist. Run `podman volume create` first.
> - `podman volume export` without `-o` writes to standard output. Redirect it or use `-o`.
> - An import never deletes files. Restore into an empty volume to get an exact copy.
> - An export of a volume in use can catch a file in the middle of a write. Stop the container for data that changes often.
> - A backup on the same disk as the volume is lost with that disk. Copy the archive to another machine.
