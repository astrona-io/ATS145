---
learning_objectives:
- Configure a container with an env file, a read-only configuration file and a secret from the shell driver
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/valkey/valkey:9.2.1-alpine` is in the container store of `student`. The folder `~/beacon-145` does not exist, and no secret and no container exist yet.
