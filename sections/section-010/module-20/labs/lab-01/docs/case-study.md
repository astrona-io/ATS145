---
learning_objectives:
- Keep data in named volumes and share host folders with SELinux labels
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`. The folder `~/site-145` holds `index.html`. The rootless container `bridge-145` runs from the `nginx` image with port 8145 published and `~/site-145` bind-mounted read-only at `/usr/share/nginx/html`. The volume `logbook-145` does not exist yet.
