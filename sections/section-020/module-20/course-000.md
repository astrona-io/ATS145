# Volume Backups, tmpfs And Image Mounts

A named volume keeps data after its container is gone, but it still lives on one machine. If the disk fails, or you remove the volume by mistake, the data is lost. A backup is a copy of the data that you keep somewhere else and can load back.

This module shows how to back up a volume into a single file and restore it into a volume again. It then adds two more kinds of mounts. A tmpfs mount holds files in memory only, for data that must not stay. An image mount places the files of an image into a container, so you can ship content such as web pages as an image.

## What you will learn

After this module, you can:

- back up a named volume into a tar file with `podman volume export`;
- restore a tar file into a volume with `podman volume import`, and know which files it keeps and which it replaces;
- give a container a tmpfs mount of a fixed size with `--tmpfs`;
- mount the files of an image into a container with `--mount type=image`.

## How the module is laid out

You start with **Back Up And Restore Volumes**, where a volume becomes a file and a file becomes a volume again. **tmpfs And Image Mounts** then adds the two other mount types. A graded lab follows right after it.

## Before you start

You should know how to create and use a named volume with `podman volume create` and `-v name:/path`, how to run and remove containers, and how to build an image from a `Containerfile` with `podman build`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
