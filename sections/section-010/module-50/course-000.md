# Multi-Arch Builds

A computer runs programs for one CPU architecture: the instruction set of its processor. Most servers and laptops with Intel or AMD processors use `amd64`, also called `x86_64`. Apple computers with M-series chips, many cloud servers and the Raspberry Pi use `arm64`, also called `aarch64`. An image holds files for one architecture, so an image built on an `amd64` machine does not run on an `arm64` machine.

This module builds one image name that works on both. `podman build --platform` builds an image for each architecture, and `--manifest` collects them in a manifest list: one name that points to one image per architecture. Then you push the whole list to a registry with `podman manifest push`, so every machine pulls the image that fits its own processor.

## What you will learn

After this module, you can:

- explain what a CPU architecture is and why an image is built for one architecture;
- explain what a manifest list (an image index) is and how Podman picks an image from it;
- build images for `linux/amd64` and `linux/arm64` with `podman build --platform` and collect them with `--manifest`;
- inspect, create, extend and remove manifest lists with `podman manifest`;
- push a manifest list with every image in it to a registry and check the result.

## How the module is laid out

You start with **Platforms And Manifest Lists**, where you build one image for two architectures and look inside the list. **Push A Manifest List** then builds a list by hand, pushes it to a registry and reads it back. A graded lab follows right after it.

## Before you start

You should know how to write a Containerfile with `FROM` and `COPY`, build it with `podman build -t`, and push an image to a registry with `podman push`. A full image name has the form `registry/name:tag`, for example `localhost:5000/pages:1.0`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. Its processor is `x86_64`, so its own architecture is `amd64`. You are logged in as `student`, a normal user. A registry runs on `localhost:5000` for your pushes; it runs as root, so it does not appear in your `podman ps`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
