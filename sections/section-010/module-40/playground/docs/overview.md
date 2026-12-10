---
learning_objectives:
- Build an image with Buildah commands, without a Containerfile
---
# Playground Guide: Buildah Without A Containerfile

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. The images `docker.io/library/busybox:1.37.0` and `docker.io/library/nginx:1.30.8-alpine` are in your store, and Buildah is installed next to Podman. Keep this shell open while you work through the pages of the module.

## Start a working container

```sh
buildah from docker.io/library/busybox:1.37.0
buildah containers
podman ps --all --external
```

## Change the file system

```sh
buildah run busybox-working-container -- sh -c 'echo "Beacon online" > /beacon.txt'
echo 'mode=orbit' > ~/beacon.conf
buildah copy busybox-working-container ~/beacon.conf /etc/beacon.conf
buildah run busybox-working-container -- cat /beacon.txt /etc/beacon.conf
```

## Configure and commit

```sh
buildah config --cmd '["cat", "/beacon.txt"]' --env BEACON_MODE=orbit \
  --label org.opencontainers.image.title=beacon --port 8080 --workingdir /srv \
  busybox-working-container
buildah commit busybox-working-container beacon:1.0
buildah rm busybox-working-container
buildah images
podman run --rm localhost/beacon:1.0
podman image inspect localhost/beacon:1.0 --format '{{.Config.Cmd}} {{.Config.Env}} {{.Config.WorkingDir}}'
```

## Write a build script

Save this as `~/build-beacon.sh`:

```sh
#!/usr/bin/env bash
set -euo pipefail
buildah from --name beacon-build docker.io/library/busybox:1.37.0
buildah run beacon-build -- sh -c 'echo "Beacon 1.1 online" > /beacon.txt'
buildah config --cmd '["cat", "/beacon.txt"]' beacon-build
buildah commit beacon-build beacon:1.1
buildah rm beacon-build
```

Run it and start the new image:

```sh
bash ~/build-beacon.sh
podman run --rm localhost/beacon:1.1
```

## Common pitfalls

> [!WARNING]
> - `buildah commit` does not remove the working container. Run `buildah rm` afterwards.
> - A change after the commit stays in the working container. Commit again to keep it.
