# Building Images

Running images that other people built gets you far, but sooner or later you need your own: your own web page, your own program, your own settings. Podman builds images for you from a Containerfile, a plain text file that lists the build steps. Underneath, `podman build` uses the code of Buildah, a separate tool from the same project that only builds images.

This section starts with a two-line Containerfile and ends with one image for several kinds of processors. On the way, you build in stages so the final image holds only what it needs, make builds fast with the build cache, keep files out of the image with `.containerignore`, and build an image with Buildah commands alone, without any Containerfile.

## What you will learn

The section moves from a first build to builds you can share with any machine:

- **Building With A Containerfile.** Write a small web page and a Containerfile, build the image with `podman build`, tag it and push it to a registry.
- **Multi-Stage Builds.** Do the work in one build stage and copy only the result into a small final image.
- **Build Cache, .containerignore And Smaller Images.** Order the steps so Podman reuses its cache, keep files out of the build context, pass values into a build and make the image smaller.
- **Buildah Without A Containerfile.** Build an image step by step with `buildah from`, `buildah run`, `buildah config` and `buildah commit`.
- **Multi-Arch Builds.** Build one image for `amd64` and `arm64` machines, collect both in a manifest list and push it to a registry.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine with SELinux turned on, where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- write a Containerfile with `FROM`, `COPY` and `RUN` and build an image from it;
- tag an image with a registry name and push it;
- split a build into stages and copy files from one stage into the next;
- use the build cache, a `.containerignore` file and build arguments;
- build and configure an image with Buildah commands;
- build an image for more than one architecture and push the manifest list.
