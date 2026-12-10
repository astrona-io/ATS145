# Buildah Without A Containerfile

A Containerfile is not the only way to build an image. Buildah, the build tool that `podman build` uses underneath, also has its own commands. Each command does one build step from the shell: start from an image, run a command, copy a file, set the default command, save the result. You can type the steps one by one, or put them in a normal shell script.

This module builds an image with these commands alone. You create a working container from a base image, change its files, set its configuration and commit it as a new image. Podman runs the result like any other image, because Buildah and Podman share one store.

## What you will learn

After this module, you can:

- create a working container with `buildah from` and list working containers with `buildah containers`;
- change the file system of a working container with `buildah run` and `buildah copy`;
- set the default command, environment variables, labels, ports and the working directory with `buildah config`;
- save an image with `buildah commit`, remove the working container with `buildah rm`, and run the image with Podman;
- explain when a shell script of Buildah commands is a good choice and when a Containerfile is.

## How the module is laid out

You start with **Working Containers**, where you create a working container and change its files. **Configure And Commit An Image** then sets the image settings, saves the image and runs it with Podman. A graded lab follows right after it.

## Before you start

You should know how to run a container with `podman run`, how to list images with `podman images`, and what the Containerfile instructions `FROM`, `RUN`, `COPY` and `CMD` do. A full image name has the form `registry/name:tag`, for example `docker.io/library/busybox:1.37.0`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on, Podman 6.1.3 and Buildah installed. You are logged in as `student`, a normal user. The images `docker.io/library/busybox:1.37.0` and `docker.io/library/nginx:1.30.8-alpine` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
