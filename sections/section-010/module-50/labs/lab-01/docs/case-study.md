---
learning_objectives:
- Build a data image for linux/amd64 and linux/arm64 into a manifest list and push the list to a registry
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. Its processor is `x86_64`, so its own platform is `linux/amd64`, and no emulation for other architectures is installed. You are logged in as `student`, a normal user. The image `docker.io/library/busybox:1.37.0` is in the container store of `student`. A registry runs as a root container on `localhost:5000` and is listed as insecure, so Podman talks to it over plain HTTP. The folder `~/pages-145` does not exist yet.
