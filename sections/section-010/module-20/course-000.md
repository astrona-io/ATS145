# Multi-Stage Builds

Many programs need tools to build them that they do not need to run. A compiler, a package manager or a script that generates files does its work once, during the build. If those tools stay in the image, every container carries them: the image is bigger, takes longer to pull and holds more software that can have security problems.

A multi-stage build solves this in one Containerfile. The first stage has the build tools and produces the result. The last stage starts from a clean base image and copies only the result from the first stage. This module builds a web page in a `busybox` stage and serves it from an `nginx` stage.

## What you will learn

After this module, you can:

- write a Containerfile with two `FROM` lines and name a stage with `AS`;
- copy a file from an earlier stage with `COPY --from=<stage>`;
- check that the final image holds none of the build stage's files;
- build only one stage with `podman build --target`, and copy a file from another image with `COPY --from=<image>`;
- find and remove the `<none>` images that a multi-stage build leaves behind.

## How the module is laid out

You start with **Build In Stages**, where you write a two-stage Containerfile and compare the stages. **Target A Stage And Copy From Images** then builds a single stage on its own, copies files from an image and cleans up the images the build leaves behind. A graded lab follows right after it.

## Before you start

You should know how to write a Containerfile with `FROM`, `COPY` and `RUN`, and how to build it with `podman build -t name:tag .`. The `.` at the end is the build context: the folder whose files the build may copy.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/busybox:1.37.0` and `docker.io/library/nginx:1.30.8-alpine` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
