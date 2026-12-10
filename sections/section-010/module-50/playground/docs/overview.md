---
learning_objectives:
- Build a data image for linux/amd64 and linux/arm64 into a manifest list and push the list to a registry
---
# Playground Guide: Multi-Arch Builds

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. The processor is `x86_64`, so the machine's own platform is `linux/amd64`. The image `docker.io/library/busybox:1.37.0` is in your store, and a registry answers on `localhost:5000`. Keep this shell open while you work through the pages of the module.

## Build a manifest list

Save this as `~/beacon/index.html`:

```html
<h1>Beacon online</h1>
```

Save this as `~/beacon/Containerfile`:

```dockerfile
FROM scratch
COPY index.html /index.html
```

Build the image for two platforms into one list and look inside it:

```sh
cd ~/beacon
podman build --platform linux/amd64,linux/arm64 --manifest beacon:1.0 .
podman manifest inspect localhost/beacon:1.0
podman image inspect --format '{{.Architecture}}' localhost/beacon:1.0
podman run --rm --mount type=image,source=localhost/beacon:1.0,destination=/pages docker.io/library/busybox:1.37.0 cat /pages/index.html
```

## Build a list by hand

```sh
podman build --platform linux/amd64 -t beacon:amd64 .
podman build --platform linux/arm64 -t beacon:arm64 .
podman manifest create beacon:2.0
podman manifest add beacon:2.0 containers-storage:localhost/beacon:amd64
podman manifest add beacon:2.0 containers-storage:localhost/beacon:arm64
podman manifest inspect localhost/beacon:2.0
podman manifest rm localhost/beacon:2.0
```

## Push and read back

```sh
podman manifest push --all localhost/beacon:1.0 localhost:5000/beacon:1.0
skopeo inspect --raw docker://localhost:5000/beacon:1.0
curl -s -H 'Accept: application/vnd.oci.image.index.v1+json' http://localhost:5000/v2/beacon/manifests/1.0
skopeo inspect --override-arch arm64 --format '{{.Os}}/{{.Architecture}}' docker://localhost:5000/beacon:1.0
```

Push the list name once more with `podman push localhost/beacon:1.0 localhost:5000/beacon:single` and compare what the registry stores for the tag `single`.

## Common pitfalls

> [!WARNING]
> - A `RUN` step fails in the `linux/arm64` build, because the machine has no emulation.
> - `podman run localhost/beacon:1.0` fails: a data image has no programs. Mount it with `--mount type=image`.
> - Push the list with `podman manifest push --all`, not with `podman push`.
