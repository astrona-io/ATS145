---
learning_objectives:
- Keep files out of a build with .containerignore, pass a build argument and squash the new layers of an image
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`. The folder `~/bridge-145` holds `index.html`, `build.log` and the folder `drafts` with `next.html`. It has no `Containerfile` and no `.containerignore` yet, and no image `localhost/bridge-145` exists.
