---
learning_objectives:
- Write a two-stage Containerfile, build one stage with --target and keep build files out of the final image
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/busybox:1.37.0` and `docker.io/library/nginx:1.30.8-alpine` are in the container store of `student`. The folder `~/bridge-145` holds one file, `status.txt`, with two lines of text. There is no Containerfile, no image named `bridge-145` and no container yet.
