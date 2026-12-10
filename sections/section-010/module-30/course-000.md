# Build Cache, .containerignore And Smaller Images

A build that runs every step from scratch each time is slow, and an image full of files nobody needs is large. Podman keeps the result of each build step and reuses it when nothing changed. It also lets you choose which files reach the build and pass values into it from the command line.

This module shows how the build cache works and how the order of the instructions decides what it can reuse. Then it keeps unwanted files out of the build with a `.containerignore` file and passes a version number into the build with a build argument. Last, it makes images smaller by combining steps, squashing layers and keeping secrets out of the image.

## What you will learn

After this module, you can:

- explain how the build cache reuses steps and order instructions so that it can;
- skip the cache with `--no-cache` and read the layers of an image with `podman history`;
- keep files out of the build context with `.containerignore`;
- declare a build argument with `ARG` and set it with `--build-arg`;
- make an image smaller with combined `RUN` steps and `--squash`, and pass a secret to a build with `--secret`.

## How the module is laid out

You start with **Layers And The Build Cache**, where you watch the cache at work. **.containerignore And Build Arguments** then controls what the build sees. **Smaller Images** makes the result lean. A graded lab follows right after it and puts the last two parts together.

## Before you start

You should know how to write a Containerfile with `FROM`, `RUN` and `COPY`, how to build it with `podman build -t`, and how to run the image with `podman run`. You should also know how to create a file with a text editor such as `nano`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
