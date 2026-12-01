---
learning_objectives:
- Build an image from a Containerfile, tag it and push it to a registry
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`. A registry runs as a root container on `localhost:5000` and is listed as insecure, so Podman talks to it over plain HTTP. The folder `~/bridge-145` does not exist yet.
