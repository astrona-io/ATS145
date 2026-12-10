# Keeping Data

A container loses every file it wrote as soon as you remove it. That is fine for a web server that only reads its pages, but a database that forgets its data with every update is no use. Podman gives you several kinds of mounts to keep data outside the container's own layer, or to keep data out of the disk altogether.

This section starts with named volumes and bind mounts, and with the SELinux labels a bind mount needs on a Fedora host. It then shows how to copy a volume to a file and back, how to give a container a folder that lives only in memory, and how to mount the files of an image into a container.

## What you will learn

The section moves from keeping data to moving and protecting it:

- **Volumes And Bind Mounts.** Keep data in a named volume, share a host folder with a bind mount, and use `:z` and `:Z` so SELinux lets the container read the folder.
- **Volume Backups, tmpfs And Image Mounts.** Export a volume to a tar file and import it again, give a container a `tmpfs` folder in memory, and mount an image as a read-only folder.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine with SELinux turned on, where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- create, list and remove volumes, and mount a volume or a host folder into a container;
- choose between `:z` and `:Z` for a bind mount on an SELinux host;
- back up a volume with `podman volume export` and restore it with `podman volume import`;
- give a container a `tmpfs` mount and an image mount.
