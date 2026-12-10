---
learning_objectives:
- Back up and restore named volumes, and use tmpfs and image mounts
---
# Playground Guide: Volume Backups, tmpfs And Image Mounts

You work in a shell on a Fedora 45 virtual machine with SELinux enforcing, logged in as `student`. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are in your store. Keep this shell open while you work through the pages of the module.

## Back up a volume

```sh
podman volume create logbook
podman run --rm -v logbook:/data docker.io/library/busybox:1.37.0 sh -c 'echo entry-1 >> /data/log.txt'
mkdir -p ~/backup
podman volume export logbook -o ~/backup/logbook.tar
tar -tvf ~/backup/logbook.tar
podman volume export logbook | gzip > ~/backup/logbook.tar.gz
ls -l ~/backup
```

## Restore a volume

```sh
podman volume import logbook-copy ~/backup/logbook.tar
podman volume create logbook-copy
podman volume import logbook-copy ~/backup/logbook.tar
podman run --rm -v logbook-copy:/data docker.io/library/busybox:1.37.0 cat /data/log.txt
gunzip -c ~/backup/logbook.tar.gz | podman volume import logbook-copy -
```

The first `import` fails because the volume does not exist yet. Add a file to `logbook-copy`, import the archive again and list `/data`: the extra file is still there.

## A tmpfs mount

```sh
podman run -d --name scratch --tmpfs /cache:size=16m docker.io/library/busybox:1.37.0 sleep 600
podman exec scratch df -h /cache
podman exec scratch sh -c 'echo temp > /cache/note.txt; ls /cache'
podman restart -t0 scratch
podman exec scratch ls /cache
podman inspect scratch --format '{{json .HostConfig.Tmpfs}}'
podman rm -f -t0 scratch
```

## An image mount

```sh
mkdir -p ~/pages && cd ~/pages
echo '<h1>Pages online</h1>' > index.html
printf 'FROM scratch\nCOPY index.html /index.html\n' > Containerfile
podman build -t pages:1.0 .
podman run -d --name site -p 8080:80 \
  --mount type=image,source=localhost/pages:1.0,destination=/usr/share/nginx/html \
  docker.io/library/nginx:1.30.8-alpine
curl http://localhost:8080
podman exec site touch /usr/share/nginx/html/new.html
podman inspect site --format '{{range .Mounts}}{{.Type}} {{.Source}} {{.Destination}} {{.RW}}{{"\n"}}{{end}}'
podman rm -f -t0 site
```

## Common pitfalls

> [!WARNING]
> - `podman volume import` adds files to a volume and never deletes the files that are already there.
> - Everything in a tmpfs mount is gone when the container stops.
> - An image mount is read-only unless you add `rw=true`, and the changes are lost with the container.
