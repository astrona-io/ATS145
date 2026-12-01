# Building With A Containerfile

Every image you have run so far came from someone else. To run your own web page or program in a container, you build your own image. Podman builds images from a Containerfile, a plain text file that lists the steps: which image to start from and which files to add.

This module writes a small web page and a Containerfile, builds an image with `podman build`, and runs it. Then it gives the image a registry name with `podman tag` and uploads it with `podman push`, so other machines can pull it.

## What you will learn

After this module, you can:

- write a Containerfile with the instructions `FROM` and `COPY`;
- build an image with `podman build -t` and read the build output;
- explain that `podman build` uses Buildah underneath and also reads a file named `Dockerfile`;
- tag an image with a registry name and push it to a registry.

## How the module is laid out

You start with **Write And Build A Containerfile**, where you build and run your own image. **Tag And Push An Image** then uploads it to a registry. A graded lab follows right after it and covers the whole path from your own files to the registry.

## Before you start

You should know how to run a container with `podman run`, how to list images with `podman images`, and how to create a file with a text editor such as `nano`. A full image name has the form `registry/name:tag`, for example `docker.io/library/nginx:1.30.8-alpine`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/nginx:1.30.8-alpine` is already stored for `student`. A registry runs on `localhost:5000` for your pushes; it runs as root, so it does not appear in your `podman ps`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
