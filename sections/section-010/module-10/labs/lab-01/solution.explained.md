---
title: Why it works
order: 20
summary: How the build context, the two image names and the push fit together, and what the checks look at.
---
# Build And Push Your Own Web Image — Why It Works

This page explains what each command does and how the grader sees the result.

## The build

`podman build -t bridge-145:1.0 .` reads `Containerfile` in the build context `.`, which is `~/bridge-145`. `FROM` starts from the `nginx` image that is already in your store, so nothing is downloaded. `COPY` takes `index.html` from the build context and puts it where `nginx` serves pages. The result is a new image with one extra layer. Podman names it `localhost/bridge-145:1.0`, because the name you gave has no registry.

## The two names

An image can have many names. `podman tag` adds `localhost:5000/bridge-145:1.0` to the same image, so both names show the same image ID. Podman reads the registry from the first part of the name, so only the second name can be pushed to `localhost:5000`.

## The push

`podman push` uploads every layer, the config and the manifest. The registry speaks plain HTTP, and the lab lists `localhost:5000` as insecure in `/etc/containers/registries.conf.d/`, so no extra flag is needed. The registry runs as root, which is why it does not show in your `podman ps`; your rootless Podman reaches it over the network like any other registry.

## How the checks look

- `image-built` reads your two files, checks that `localhost/bridge-145:1.0` exists and runs it to read `/usr/share/nginx/html/index.html`. The page must contain `Bridge 145 online`.
- `image-tagged` compares the image IDs of the two names.
- `image-pushed` asks the registry for the tags of `bridge-145`.
