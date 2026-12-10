# Secrets And Configuration

Most programs need settings before they start: a mode, a region, a memory limit, and often a password. The quick way is to type each value on the `podman run` command line, but then the values are in your shell history, and a password sits in plain text in the output of `podman inspect`. Podman has better places for both kinds of values.

This section starts with Podman secrets, which keep a password in one place and hand it to the container only when it runs. It then moves the plain settings into an environment file and a configuration file, and shows the secret drivers that decide where Podman stores a secret.

## What you will learn

The section moves from one password to the full configuration of a service:

- **Secrets.** Store a password with `podman secret create` and give it to a PostgreSQL database as a file, not as a plain environment variable.
- **Env Files, Config Mounts And Secret Drivers.** Pass settings with `--env-file`, mount a configuration file read-only, and store a secret with the `shell` driver.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine with SELinux turned on, where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- create, list and remove secrets, and explain why a secret is safer than an environment variable;
- give a secret to a container as a file or as an environment variable;
- pass settings with an environment file and mount a configuration file read-only;
- choose a secret driver and store a secret with the `shell` driver.
