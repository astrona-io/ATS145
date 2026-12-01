# Tag And Push An Image

Your image `localhost/bridge:1.0` lives only in your own store. Another machine cannot run it, and a colleague cannot pull it. To share an image, you upload it to a registry. Podman decides where to upload from the image name, so first you give the image a name that contains the registry, and then you push it.

## Give the image a registry name

The first part of a full image name is the registry. `localhost/bridge:1.0` has no real registry: `localhost/` only marks an image you built yourself. Your playground runs a registry on `localhost:5000`, so the image needs the name `localhost:5000/bridge:1.0`.

`podman tag` adds a second name to an image. It does not copy anything:

```sh
podman tag localhost/bridge:1.0 localhost:5000/bridge:1.0
podman images --format '{{.Repository}}:{{.Tag}} {{.ID}}' | grep bridge
```

```text
localhost/bridge:1.0 239f71ef86f7
localhost:5000/bridge:1.0 239f71ef86f7
```

Both names show the same image ID, so they are two names for one image. Removing one name with `podman rmi` leaves the other in place.

You can also give the registry name straight away when you build, with `podman build -t localhost:5000/bridge:1.0 .`. The `-t` flag can be given more than once, so one build can set both names.

## Push the image

`podman push` uploads the image to the registry in its name:

```sh
podman push localhost:5000/bridge:1.0
```

```text
Getting image source signatures
Copying blob sha256:152a5a0b288b44ba0ec5eb9bbcd09abbbdd1ee8178f6d61f51a956a545cd7985
Copying blob sha256:3d971ddbca237031066ab6609a11ae2e9e5b109da24d5c5d94d2e584dd94bd54
Copying blob sha256:12a2a4861d61165225b4f5d00de52c61640b70feb2fad55e5933c7c8d7e8220f
Copying config sha256:239f71ef86f7994767436586f77c3e365b779bbe3499ac8f278086b0d23cb950
Writing manifest to image destination
```

The real output has nine `Copying blob` lines, one for each layer; three are shown here. Podman copies every layer, the config and finally the manifest, the list that ties them together. The layers of the `nginx` base image are part of your image, so they are uploaded too.

![Diagram: podman tag adds the name localhost:5000/bridge:1.0 to the image localhost/bridge:1.0 in the store of student; podman push then uploads the layers, the config and the manifest to the registry on localhost:5000](images/tag-and-push.svg)

The drawing shows the two steps: a new name in your store, then the upload.

## Check the registry

A registry answers simple HTTP requests. The path `/v2/<name>/tags/list` lists the tags it stores for one image:

```sh
curl http://localhost:5000/v2/bridge/tags/list
```

```text
{"name":"bridge","tags":["1.0"]}
```

The tag `1.0` is in the registry. Any machine that can reach the registry can now run `podman pull localhost:5000/bridge:1.0`.

## Plain HTTP and TLS

Podman talks to registries over HTTPS and checks their certificate. The playground registry speaks plain HTTP, so it is listed as `insecure = true` in a file under `/etc/containers/registries.conf.d/`. Without that entry, the push fails:

```text
Error: trying to reuse blob sha256:3d971ddbca237031066ab6609a11ae2e9e5b109da24d5c5d94d2e584dd94bd54 at destination: pinging container registry localhost:5000: Get "https://localhost:5000/v2/": http: server gave HTTP response to HTTPS client
```

For a single command, `podman push --tls-verify=false` has the same effect. Use either only for a test registry on your own machine. A real registry has a certificate and needs neither.

## Log in to a real registry

Public registries such as Quay.io or Docker Hub accept a push only from a logged-in user. `podman login quay.io` asks for your user name and password and saves a token in `${XDG_RUNTIME_DIR}/containers/auth.json`. `podman logout quay.io` removes it. The image name then starts with the registry and your account, for example `quay.io/<account>/bridge:1.0`.

You gave your image a registry name with `podman tag` and uploaded it with `podman push`. The registry now holds the image, and any machine that can reach it can pull and run your web page.

## Common pitfalls

> [!WARNING]
> - `podman push localhost/bridge:1.0` does not reach the registry. `localhost/` is not a registry address; tag the image with `localhost:5000/` first.
> - A push to a plain HTTP registry fails without the `insecure` entry or `--tls-verify=false`.
> - `podman tag` adds a name; it does not rename. The old name stays until you remove it.
