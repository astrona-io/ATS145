---
title: Terminal walkthrough
order: 10
summary: Export logbook-145 to a tar file, import it into a new volume, then run bridge-145 with an image mount and a 16 MB tmpfs.
---
# Back Up A Volume And Serve Pages From An Image — Solution

You solve this lab with two volume commands and one new container. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

```sh
podman volume ls
podman images localhost/pages-145
podman ps -a
```

The volume `logbook-145` and the image `localhost/pages-145:1.0` exist, and no container runs. Every check fails at this point.

## Step 2: export the volume (check `backup-created`)

```sh
mkdir -p ~/backup
podman volume export logbook-145 -o ~/backup/logbook-145.tar
tar -tvf ~/backup/logbook-145.tar
```

The archive lists the file `log.txt`.

## Step 3: restore it into a new volume (check `volume-restored`)

`podman volume import` needs a volume that already exists, so create it first:

```sh
podman volume create logbook-copy-145
podman volume import logbook-copy-145 ~/backup/logbook-145.tar
podman run --rm -v logbook-copy-145:/data docker.io/library/busybox:1.37.0 cat /data/log.txt
```

`cat` prints the two log entries `entry-145-1` and `entry-145-2`.

## Step 4: run the web server (checks `image-mounted` and `tmpfs-cache`)

```sh
podman run -d --name bridge-145 -p 8145:80 \
  --mount type=image,source=localhost/pages-145:1.0,destination=/usr/share/nginx/html \
  --tmpfs /cache:size=16m \
  docker.io/library/nginx:1.30.8-alpine
```

## Step 5: check the result

```sh
curl http://localhost:8145
podman exec bridge-145 df -h /cache
podman inspect bridge-145 --format '{{json .HostConfig.Tmpfs}}'
```

`curl` prints `<h1>Pages 145 online</h1>`, and `/cache` is a `tmpfs` of 16.0M. The checks `image-mounted` and `tmpfs-cache` pass.

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
