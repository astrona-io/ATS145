# Smaller Images

Every layer is stored and downloaded with the image. A large image takes longer to push and pull and fills the disk of every machine that runs it. This part shows three ways to keep images small: combine steps, squash layers and pick a small base image. It ends with build secrets, which keep a password out of the image.

## A deleted file still takes space

A file deleted in a later step is gone from the container, but the layer that added it still holds it. Create a folder for the test and move into it:

```sh
mkdir -p ~/cargo
cd ~/cargo
```

Save this as `~/cargo/Containerfile.two`:

```dockerfile
FROM docker.io/library/busybox:1.37.0
RUN dd if=/dev/zero of=/tmp/download.bin bs=1M count=20
RUN rm /tmp/download.bin
```

The first `RUN` step writes a 20 MB file, as a download would. The second step deletes it. Save this as `~/cargo/Containerfile.one`, which does the same in one step:

```dockerfile
FROM docker.io/library/busybox:1.37.0
RUN dd if=/dev/zero of=/tmp/download.bin bs=1M count=20 && rm /tmp/download.bin
```

`-f` names the Containerfile to read. Build both:

```sh
podman build -f Containerfile.two -t cargo:two .
podman build -f Containerfile.one -t cargo:one .
```

Then check the result:

```sh
podman images --filter reference=localhost/cargo
```

`localhost/cargo:two` is about 25 MB and `localhost/cargo:one` about 4 MB. In the one-step build the file is created and removed inside the same layer, so the layer never holds it. Join commands that create and remove temporary files with `&&` in one `RUN` step.

## Squash the new layers

`podman build --squash` merges all the layers that the build creates into one layer and keeps the layers of the base image as they are. `--squash-all` merges the base layers too, into one layer for the whole image.

Count the layers with `podman image inspect`. `{{len .RootFS.Layers}}` prints the number of layers:

```sh
podman image inspect docker.io/library/nginx:1.30.8-alpine --format '{{len .RootFS.Layers}}'
```

This prints `8`. The image `localhost/site:2.0`, which adds one `RUN` and one `COPY` step to `nginx`, has `10`. Build the same folder squashed:

```sh
cd ~/site
podman build --squash --build-arg VERSION=3.0 -t site:3.0 .
```

Then check the result:

```sh
podman image inspect localhost/site:3.0 --format '{{len .RootFS.Layers}}'
```

This prints `9`: the eight layers of `nginx` plus one new layer. With `--squash-all`, the same command prints `1`.

Squashing also lets a file deleted in a later step disappear for good: `cargo:two` built with `--squash` is about 4 MB too. Keep the base layers with `--squash`: a machine that already has `nginx` then downloads only your one new layer. An image built with `--squash-all` shares no layer with anything, so every machine downloads all of it.

## Pick a small base image

The base image is often the largest part of an image. Many images come in a small variant, often marked `alpine` or `slim` in the tag. `nginx:1.30.8-alpine` is one of them. Check that the program you need runs in the small variant: an Alpine image uses different system libraries and a different package tool from a Fedora or Debian image.

## Pass a secret to the build

A step sometimes needs a password, for example to download from a private server. A build argument shows in `podman history`, and a `COPY` of the password file puts it in a layer. A build secret does neither: Podman mounts the file only while one `RUN` step runs.

Save this as `~/cargo/token.txt`:

```text
token-145
```

Save this as `~/cargo/Containerfile.secret`:

```dockerfile
FROM docker.io/library/busybox:1.37.0
RUN --mount=type=secret,id=token wc -c < /run/secrets/token > /token-size.txt
```

`--secret id=token,src=token.txt` gives the build the file under the name `token`. The step reads it at `/run/secrets/token` and writes only the number of characters into the image. Build it:

```sh
cd ~/cargo
podman build -f Containerfile.secret --secret id=token,src=token.txt -t cargo:secret .
```

Then check the result:

```sh
podman run --rm localhost/cargo:secret cat /token-size.txt
podman history --format '{{.CreatedBy}}' localhost/cargo:secret
```

The first command prints `9`, the length of `token-145`. The history shows the `RUN --mount` line but no secret value, and the image holds no `/run/secrets/token` file.

## Common pitfalls

> [!WARNING]
> - `rm` in a later `RUN` step does not make an image smaller. Create and remove the file in the same step.
> - `--squash-all` gives the smallest number of layers but shares no layer with the base image. Use `--squash` unless you need one single layer.
> - A secret file in the build context still reaches the image through `COPY .`. List it in `.containerignore` too.
