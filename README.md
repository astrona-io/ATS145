<p align="center">
  <a href="https://astrona.io/courses/podman">
    <img src="https://astrona.io/courses/podman/domains/ATS145.svg" alt="ATS145: Building Images And Keeping Data, part of the Podman Fundamentals course on Astrona" width="100%">
  </a>
</p>

# Podman Fundamentals - Building Images And Keeping Data (ATS145)

Build your own images, keep data outside your containers and hand passwords to them safely. This course is the fourth domain of Podman Fundamentals, the Astrona training path ATP027, and is 15% of the path. It is an Astrona course, not a certification.

You read how each idea works, try it in your own playground, and then prove it in a graded lab. Take the course on [Astrona](https://astrona.io/courses/podman).

## What you will learn

**Building with a Containerfile.** Write a Containerfile, build an image with `podman build`, tag it with a registry name and push it.

- Write And Build A Containerfile
- Tag And Push An Image

**Volumes and bind mounts.** Keep data in named volumes, share host folders with bind mounts, and label them for SELinux with `:z` and `:Z`.

- Named Volumes
- Bind Mounts And SELinux

**Secrets.** Store passwords as Podman secrets and give them to containers as files instead of environment variables.

- Create And Manage Secrets
- Use A Secret In A Container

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
