# Secrets

A database needs a password before it starts. The quick way is an environment variable on the `podman run` command line, but then the password is in your shell history, in the output of `podman inspect` and in the environment of every process in the container. Podman secrets keep the password in one place and hand it to the container only when it runs.

This module stores a password with `podman secret create`, lists and removes secrets, and gives a secret to a PostgreSQL container as a file. You also see why a secret is safer than a plain environment variable.

## What you will learn

After this module, you can:

- create, list, inspect and remove secrets with `podman secret`;
- explain why a password in `-e` is visible to anyone who can run `podman inspect`;
- give a secret to a container as a file in `/run/secrets/` or as an environment variable;
- start PostgreSQL with its password read from a secret file.

## How the module is laid out

You start with **Create And Manage Secrets**, where you store and inspect a password. **Use A Secret In A Container** then hands it to a database. A graded lab follows right after it.

## Before you start

You should know how to run a container with `podman run`, pass an environment variable with `-e`, and run a command in a container with `podman exec`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/postgres:18.7-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
