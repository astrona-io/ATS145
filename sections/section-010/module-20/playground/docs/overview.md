---
learning_objectives:
- Keep data in named volumes and share host folders with SELinux labels
---
# Playground Guide: Volumes And Bind Mounts

You work in a shell on a Fedora 45 virtual machine with SELinux enforcing, logged in as `student`. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are in your store. Keep this shell open while you work through the pages of the module.

## Named volumes

```sh
podman volume create logbook
podman volume ls
podman volume inspect logbook
podman run --rm -v logbook:/data docker.io/library/busybox:1.37.0 sh -c 'echo entry-1 >> /data/log.txt'
podman run --rm -v logbook:/data docker.io/library/busybox:1.37.0 cat /data/log.txt
```

Start a container that keeps the volume busy, then try to remove the volume:

```sh
podman run -d --name keeper -v logbook:/data docker.io/library/busybox:1.37.0 sleep 600
podman volume rm logbook
podman rm -f keeper
podman volume rm logbook
```

## Bind mounts and SELinux

```sh
mkdir -p ~/site
echo '<h1>Logbook</h1>' > ~/site/index.html
ls -Zd ~/site
podman run --rm -v ~/site:/usr/share/nginx/html docker.io/library/nginx:1.30.8-alpine cat /usr/share/nginx/html/index.html
podman run --rm -v ~/site:/usr/share/nginx/html:Z docker.io/library/nginx:1.30.8-alpine cat /usr/share/nginx/html/index.html
ls -Zd ~/site
podman run --rm -v ~/site:/usr/share/nginx/html:z docker.io/library/nginx:1.30.8-alpine cat /usr/share/nginx/html/index.html
ls -Zd ~/site
```

Compare the three labels.

## A web server with both mounts

```sh
podman run -d --name site -p 8080:80 -v ~/site:/usr/share/nginx/html:ro,Z -v logbook:/data docker.io/library/nginx:1.30.8-alpine
curl http://localhost:8080
echo '<h1>Logbook, edited</h1>' > ~/site/index.html
curl http://localhost:8080
podman inspect site --format '{{range .Mounts}}{{.Type}} {{.Source}} {{.Destination}}{{"\n"}}{{end}}'
podman rm -f site
```

## Common pitfalls

> [!WARNING]
> - Never relabel a system folder such as `/home` or `/etc`.
> - A typo in a volume name creates a new, empty volume.
