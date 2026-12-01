---
learning_objectives:
- Build an image from a Containerfile, tag it and push it to a registry
---
# Playground Guide: Building With A Containerfile

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are in your store, and a registry answers on `localhost:5000`. Keep this shell open while you work through the pages of the module.

## Build an image

Save this as `~/bridge/index.html`:

```html
<h1>Bridge online</h1>
```

Save this as `~/bridge/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
COPY index.html /usr/share/nginx/html/index.html
```

Build the image and read the page from a container:

```sh
cd ~/bridge
podman build -t bridge:1.0 .
podman images
podman run --rm localhost/bridge:1.0 cat /usr/share/nginx/html/index.html
```

Change `index.html`, build again with the tag `1.1` and compare the image IDs.

## Tag and push

```sh
podman tag localhost/bridge:1.0 localhost:5000/bridge:1.0
podman images
podman push localhost:5000/bridge:1.0
curl http://localhost:5000/v2/bridge/tags/list
```

Remove the local copy and pull it back from the registry:

```sh
podman rmi localhost:5000/bridge:1.0
podman pull localhost:5000/bridge:1.0
```

## Try a RUN step

Save this as `~/note/Containerfile`:

```dockerfile
FROM docker.io/library/busybox:1.37.0
RUN echo "built at $(date)" > /note.txt
CMD ["cat", "/note.txt"]
```

```sh
cd ~/note
podman build -t note:1.0 .
podman run --rm localhost/note:1.0
```

## Common pitfalls

> [!WARNING]
> - Do not forget the `.` at the end of `podman build`.
> - Push the name that starts with `localhost:5000/`, not the `localhost/` name.
