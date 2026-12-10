# Env Files, Config Mounts And Secret Drivers

A real service needs more than one password. A cache like Valkey needs a few plain settings, a configuration file and a password. Typing all of that on the `podman run` command line gets long, is easy to get wrong, and puts the password where anyone who runs `podman inspect` can read it.

This module moves each kind of setting to the right place. Plain settings go into an env file. A configuration file is mounted read-only into the container. The password goes into a secret, and you choose the secret driver, the part of Podman that decides where the value is stored.

## What you will learn

After this module, you can:

- pass many environment variables at once with `--env-file`, and know which lines Podman skips;
- mount a single configuration file read-only with the right SELinux label;
- name the `file`, `pass` and `shell` secret drivers and what each one does;
- store a secret with the `shell` driver in a folder you choose;
- choose between a secret as a file and a secret as an environment variable.

## How the module is laid out

You start with **Env Files And Configuration Mounts**, where you give Valkey its settings and its configuration file. **Secret Drivers** then stores its password with a driver you pick and hands it to Valkey. A graded lab follows right after it.

## Before you start

You should know how to run a container with `podman run`, mount a file with `-v`, create a secret with `podman secret create` and run a command in a container with `podman exec`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/valkey/valkey:9.2.1-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
