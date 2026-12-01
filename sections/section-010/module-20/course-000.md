# Volumes And Bind Mounts

A container writes its files into its own thin layer on top of the image. When you remove the container, that layer and every file in it are gone. A database that loses its data with every update is no use, and a web server that needs a rebuild for every changed page is slow to work with.

This module keeps data outside the container. A named volume is storage that Podman manages for you and that outlives any container. A bind mount shares a folder of your own with a container. On a host with SELinux, such as Fedora, a bind mount also needs the right label, or the container cannot read the folder.

## What you will learn

After this module, you can:

- create, list, inspect and remove named volumes;
- mount a volume into a container with `-v name:/path` and keep its data after the container is gone;
- share a host folder with a container through a bind mount, read-only when the container only needs to read;
- choose between the `:z` and `:Z` options so SELinux lets a container use a bind mount.

## How the module is laid out

You start with **Named Volumes**, where data outlives its container. **Bind Mounts And SELinux** then shares a folder of your own and explains the SELinux labels. A graded lab follows right after it.

## Before you start

You should know how to run, list and remove containers with `podman run`, `podman ps` and `podman rm`, and how to run a command inside a container with `podman exec`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
