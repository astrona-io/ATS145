<p align="center">
  <a href="https://astrona.io/courses/podman">
    <img src="https://astrona.io/courses/podman/domains/ATS145.svg" alt="ATS145: Building Images And Keeping Data, part of the Podman Fundamentals course on Astrona" width="100%">
  </a>
</p>

# Podman Fundamentals - Building Images And Keeping Data (ATS145)

Build your own images, keep data outside your containers and hand settings and passwords to them safely. This course is the fourth domain of Podman Fundamentals, the Astrona training path ATP027, and is 15% of the path. It is an Astrona course, not a certification.

You read how each idea works, try it in your own playground, and then prove it in a graded lab. Take the course on [Astrona](https://astrona.io/courses/podman).

## What you will learn

### Building Images

**Building with a Containerfile.** Write a Containerfile, build an image with `podman build`, tag it with a registry name and push it.

- Write And Build A Containerfile
- Tag And Push An Image

**Multi-stage builds.** Build in a busybox stage, copy only the result into an nginx image with `COPY --from`, build one stage with `--target` and clean up stage images.

- Build In Stages
- Target A Stage And Copy From Images

**Build cache, .containerignore and smaller images.** Reuse the build cache, keep unwanted files out of the build, pass a version as a build argument and make images smaller.

- Layers And The Build Cache
- .containerignore And Build Arguments
- Smaller Images

**Buildah without a Containerfile.** Build an image step by step with `buildah from`, `run`, `copy`, `config` and `commit`, then run it with Podman.

- Working Containers
- Configure And Commit An Image

**Multi-arch builds.** Build one image for `linux/amd64` and `linux/arm64` with `podman build --platform --manifest`, inspect the manifest list and push it with `podman manifest push --all`.

- Platforms And Manifest Lists
- Push A Manifest List

### Keeping Data

**Volumes and bind mounts.** Keep data in named volumes, share host folders with bind mounts, and label them for SELinux with `:z` and `:Z`.

- Named Volumes
- Bind Mounts And SELinux

**Volume backups, tmpfs and image mounts.** Back up and restore volumes with `podman volume export` and `import`, keep temporary files in a `tmpfs`, and mount the files of an image into a container.

- Back Up And Restore Volumes
- tmpfs And Image Mounts

### Secrets And Configuration

**Secrets.** Store passwords as Podman secrets and give them to containers as files instead of environment variables.

- Create And Manage Secrets
- Use A Secret In A Container

**Env files, config mounts and secret drivers.** Pass settings with env files, mount a configuration file read-only, and store passwords with the `file`, `pass` or `shell` secret driver.

- Env Files And Configuration Mounts
- Secret Drivers

## How the course works

- **Reading pages** explain one idea at a time, with real commands and output.
- **Playgrounds** are private, ungraded Fedora Linux virtual machines (QEMU) with SELinux enforcing, for following along as the normal user `student`.
- **Labs** give you a short task in a fresh virtual machine and grade the result.
- **Knowledge checks** close each module with a short quiz, and a final quiz closes the course.

You start playgrounds and labs with the `astrona` CLI. Linux is the default host; on macOS and Windows, Podman runs inside a Linux virtual machine that `podman machine` manages.

## Contributing

Found a mistake or want to improve something? See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Created by Astrona.io. Course content is licensed under [CC BY-NC-SA 4.0](LICENSE-CONTENT), and code under [AGPL v3](LICENSE). See [NOTICE](NOTICE) for details.
