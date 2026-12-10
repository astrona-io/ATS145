# Platforms And Manifest Lists

Your team builds an image on an `amd64` laptop and pushes it. A colleague pulls it on an `arm64` server, and the container does not start, or the pull finds no image for that machine. The image was built for one processor only. This part shows how to build the same image for two architectures and keep both under one name.

## Architectures and platforms

A CPU architecture is the instruction set a processor understands. A program compiled for `amd64` holds `amd64` instructions, and an `arm64` processor cannot run them. Every image therefore records the architecture its programs were built for, and every layer that holds programs holds them for that one architecture.

Podman names an architecture together with its operating system as a platform: `os/architecture`, for example `linux/amd64` or `linux/arm64`. Podman and the registry use this pair to decide which image fits a machine. Your playground has an `x86_64` processor, so its platform is `linux/amd64`.

That leads to the real question: how does one name, such as `beacon:1.0`, point to a different image on each machine?

## The manifest list

Every image has a manifest: a small JSON (JavaScript Object Notation) document that lists the image's config and its layers by digest. A digest is the `sha256:` checksum of a piece of content, so it names that content exactly.

A manifest list is one more JSON document on top. It holds no layers. It lists several image manifests, each with its digest and its platform. The Open Container Initiative (OCI), the group that writes the image standards, calls it an image index, and Docker calls it a manifest list; both mean the same thing, and Podman accepts both.

![Diagram: the manifest list localhost/beacon:1.0 points to one image manifest for linux/amd64 and one for linux/arm64; each manifest points to its own config and to the same layer with index.html; an amd64 machine pulls the amd64 image and an arm64 machine pulls the arm64 image](images/manifest-list.svg)

The drawing shows how one name leads each machine to the image for its own platform.

When you pull or run a manifest list, Podman reads the list, finds the entry for the platform of your machine and uses only that image. The registry does none of the choosing; the client on each machine picks its own entry.

## Build for two platforms

A build for a foreign architecture has one hard limit. A `RUN` instruction starts a program inside the image during the build, and that program is built for the image's architecture. On an `amd64` machine, a `RUN` step of a `linux/arm64` build needs either a native `arm64` build machine or emulation: QEMU (Quick Emulator) user-mode programs, installed on Fedora by the `qemu-user-static` package, that translate the foreign instructions. Emulation is slow and needs extra setup, so this module avoids it.

`FROM scratch` and `COPY` need no emulation. `scratch` is an empty starting point, not a real image, and `COPY` only copies files. An image built this way is a data image: it holds files and no programs, so its content is the same for every architecture. Only the platform recorded in its config differs.

Create the folder for the build context and move into it:

```sh
mkdir -p ~/beacon
cd ~/beacon
```

Save this as `~/beacon/index.html`:

```html
<h1>Beacon online</h1>
```

Save this as `~/beacon/Containerfile`:

```dockerfile
FROM scratch
COPY index.html /index.html
```

`podman build --platform` takes a comma-separated list of platforms and runs one build for each. `--manifest` names a manifest list; Podman creates the list if it does not exist and adds every image it builds to it. Build it:

```sh
podman build --platform linux/amd64,linux/arm64 --manifest beacon:1.0 .
```

```text
[linux/amd64] STEP 1/2: FROM scratch
[linux/amd64] STEP 2/2: COPY index.html /index.html
[linux/amd64] COMMIT
--> d389eeeffd80
[linux/arm64] STEP 1/2: FROM scratch
d389eeeffd80406f...
[linux/arm64] STEP 2/2: COPY index.html /index.html
[linux/arm64] COMMIT
--> 7809c86b5f45
7809c86b5f45...
```

The output is shortened: the long image IDs are cut. Each line starts with the platform it belongs to, and the two builds run at the same time, so their lines can mix and come in a different order on your machine. Your IDs differ too. `--manifest` adds the `localhost/` prefix to the name, as `-t` does, so the list is called `localhost/beacon:1.0`.

## Look inside the list

`podman images` now shows the list `localhost/beacon:1.0` and two images named `<none>`, one per platform. The images have no name of their own; the list is how you reach them.

`podman manifest inspect` prints the manifest list itself:

```sh
podman manifest inspect localhost/beacon:1.0
```

```text
{
    "schemaVersion": 2,
    "mediaType": "application/vnd.oci.image.index.v1+json",
    "manifests": [
        {
            "mediaType": "application/vnd.oci.image.manifest.v1+json",
            "digest": "sha256:...",
            "platform": {
                "architecture": "amd64",
                "os": "linux"
            }
        },
        {
            "mediaType": "application/vnd.oci.image.manifest.v1+json",
            "digest": "sha256:...",
            "platform": {
                "architecture": "arm64",
                "os": "linux"
            }
        }
    ]
}
```

The output is shortened: the digests are cut and the `size` field of each entry is left out. The `mediaType` at the top says this is an OCI image index. Each entry in `manifests` points to one image manifest by digest and names its platform. The order of the entries can differ on your machine.

`podman manifest exists` answers a yes-or-no question with its exit code, which makes it useful in scripts. It exits with `0` when the name is a manifest list, and with an error code when the name is missing or is a plain image:

```sh
podman manifest exists localhost/beacon:1.0
echo $?
```

```text
0
```

## Which image does Podman pick?

Ask for the architecture of the list name, and Podman answers for one image only:

```sh
podman image inspect --format '{{.Architecture}}' localhost/beacon:1.0
```

On the `x86_64` playground, this prints:

```text
amd64
```

Podman resolved the list to the entry for your own platform. On an `arm64` machine, the same command prints `arm64`. The output of this command depends on the architecture of the machine that runs it.

The image has no programs, so `podman run localhost/beacon:1.0` fails: there is no command to start. You read a data image by mounting it into a container that has programs. `--mount type=image` mounts the files of an image, read-only, at a folder in the container:

```sh
podman run --rm --mount type=image,source=localhost/beacon:1.0,destination=/pages docker.io/library/busybox:1.37.0 cat /pages/index.html
```

```text
<h1>Beacon online</h1>
```

Podman picked the image for your platform from the list and mounted its files at `/pages` in the `busybox` container.

You built one data image for two platforms with a single `podman build`, and the manifest list `localhost/beacon:1.0` holds both. The list lives only in your own store so far, and a machine of the other architecture cannot use it yet.

## Common pitfalls

> [!WARNING]
> - A `RUN` step in a build for a foreign architecture fails without emulation or a native build machine. Keep cross-platform builds without `RUN`, or build each platform on its own machine.
> - `podman run` on a `FROM scratch` data image fails with `Error: crun: cannot find `` in $PATH`. The image has no programs; mount it into another container with `--mount type=image`.
> - `podman image inspect` on a list name shows only the image for your own platform. Use `podman manifest inspect` to see every platform.
> - `-t` and `--manifest` are different. `-t` names one image; `--manifest` adds the images to a manifest list.
