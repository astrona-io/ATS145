# Push A Manifest List

A manifest list in your own store helps nobody else. Other machines pull from a registry, so the list and every image in it must get there. This part builds a list by hand to show what a list is made of, then pushes a list to the registry on `localhost:5000` and reads it back the way a client does.

The commands below use the folder `~/beacon` with `index.html` (`<h1>Beacon online</h1>`) and a `Containerfile` with two lines, `FROM scratch` and `COPY index.html /index.html`, and the manifest list `localhost/beacon:1.0` built from them with `podman build --platform linux/amd64,linux/arm64 --manifest beacon:1.0 .`.

## Build a list by hand

`podman build --manifest` does two jobs at once: it builds the images and adds them to a list. You can also do the two jobs one at a time. That is how you combine images built on different machines, for example an `arm64` image built on an `arm64` server and an `amd64` image built on your laptop.

First build one image per platform. `--platform` with a single platform and `-t` builds one plain image:

```sh
cd ~/beacon
podman build --platform linux/amd64 -t beacon:amd64 .
podman build --platform linux/arm64 -t beacon:arm64 .
```

`podman manifest create` makes an empty manifest list and prints its ID. `podman manifest add` adds an image to the list and prints the ID of the list again. The `containers-storage:` prefix tells Podman to take the image from your local store instead of from a registry:

```sh
podman manifest create beacon:2.0
podman manifest add beacon:2.0 containers-storage:localhost/beacon:amd64
podman manifest add beacon:2.0 containers-storage:localhost/beacon:arm64
```

Podman reads the platform of each image from its config and writes it into the list entry. Check the platforms in the list:

```sh
podman manifest inspect localhost/beacon:2.0 | grep architecture
```

```text
                "architecture": "amd64",
                "architecture": "arm64",
```

The hand-made list `localhost/beacon:2.0` has the same platforms as the list that `--manifest` built. The digests in its entries can differ from the built list, because `podman manifest add` writes the image manifests again when it adds them.

`podman manifest rm` removes a manifest list from your store. It prints the name it untagged and the ID it deleted:

```sh
podman manifest rm localhost/beacon:2.0
```

It removes only the list. The images `localhost/beacon:amd64` and `localhost/beacon:arm64` stay in your store; remove them with `podman rmi` when you no longer need them.

## Push every image in the list

`podman manifest push` uploads a manifest list to a registry. With `--all`, it first uploads every image the list points to, then the list itself. The first name is the list in your store, the second is the name in the registry:

```sh
podman manifest push --all localhost/beacon:1.0 localhost:5000/beacon:1.0
```

```text
Getting image list signatures
Copying 2 images generated from 2 images in list
Copying image sha256:6adebb07... (1/2)
Getting image source signatures
Copying blob sha256:402e7919...
Copying config sha256:72efeeec...
Writing manifest to image destination
Copying image sha256:7abf39d7... (2/2)
Getting image source signatures
Copying blob sha256:402e7919...
Copying config sha256:c8f90498...
Writing manifest to image destination
Writing manifest list to image destination
Storing list signatures
```

The output is shortened: the digests are cut, and yours differ. Podman copied two images, then wrote the manifest list. Both images upload the same blob, the layer with `index.html`, because a data image has the same files on every platform; only the configs differ. The registry on `localhost:5000` uses plain HTTP and is marked as insecure in the playground's Podman configuration, so the push needs no `--tls-verify=false`.

## Read the list from the registry

A client never sees your store, only what the registry returns. Skopeo is a tool from the same project as Podman that reads and copies images in registries without pulling them. `skopeo inspect --raw` prints the manifest exactly as the registry stores it:

```sh
skopeo inspect --raw docker://localhost:5000/beacon:1.0
```

It prints the same index JSON as `podman manifest inspect`, on one line, with the `mediaType` `application/vnd.oci.image.index.v1+json` and one entry for `amd64` and one for `arm64`.

A registry speaks HTTP, so `curl` can ask it as well. A client tells the registry which manifest formats it understands with the `Accept` header. Ask for an OCI image index:

```sh
curl -s -H 'Accept: application/vnd.oci.image.index.v1+json' http://localhost:5000/v2/beacon/manifests/1.0
```

The registry returns the index, with `"architecture":"amd64"` and `"architecture":"arm64"` in its entries. This is what every client receives first when it pulls `localhost:5000/beacon:1.0`; it then picks the entry for its own platform and pulls only that image.

`skopeo inspect` without `--raw` does the same picking. `--override-arch` makes it pick as if it ran on another architecture:

```sh
skopeo inspect --override-arch arm64 --format '{{.Os}}/{{.Architecture}}' docker://localhost:5000/beacon:1.0
```

```text
linux/arm64
```

Skopeo read the index and followed the `arm64` entry, even on an `amd64` machine.

You built a manifest list by hand with `podman manifest create` and `add`, removed it with `podman manifest rm`, and pushed a full list with `podman manifest push --all`. The registry now hands every machine the index, and each machine pulls the image for its own platform. A data image works this way without emulation; an image with programs needs each platform's programs, built natively or under emulation, before the same steps apply.

## Common pitfalls

> [!WARNING]
> - `podman push localhost/beacon:1.0 localhost:5000/beacon:1.0` with a list name uploads one image manifest, for your own platform only, not the list. Use `podman manifest push --all`.
> - `podman manifest add` without the `containers-storage:` prefix looks for the image in a registry, not in your store.
> - `podman manifest rm` removes only the list. The images it pointed to stay in your store.
> - `podman image inspect` and `skopeo inspect` without `--raw` show one image, picked for a platform. Read the list itself with `podman manifest inspect`, `skopeo inspect --raw` or `curl`.
