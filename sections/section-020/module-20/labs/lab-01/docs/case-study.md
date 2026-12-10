---
learning_objectives:
- Back up and restore named volumes, and use tmpfs and image mounts
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are in the container store of `student`. The volume `logbook-145` holds the file `log.txt` with two log entries. The image `localhost/pages-145:1.0` holds only the web page `index.html`. The folder `~/backup`, the volume `logbook-copy-145` and the container `bridge-145` do not exist yet.
