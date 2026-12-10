---
title: Why it works
order: 20
summary: How each file and the secret reach Valkey, why the shell driver needs single quotes and what the checks look at.
---
# Configure A Cache With An Env File, A Configuration File And A Shell Secret — Why It Works

This page explains how each piece reaches Valkey and how the grader tests it.

## The env file

`--env-file` reads one `KEY=value` line at a time. Podman skips the comment line that starts with `#` and sets the other lines as environment variables. These values are not secret: `podman inspect beacon-145` shows them in plain text under `Config.Env`, which is why the password is not in this file.

## The configuration file

`-v ~/beacon-145/valkey.conf:/usr/local/etc/valkey/valkey.conf:ro,Z` mounts one file, not a folder. `ro` makes it read-only inside the container. `Z` gives the file an SELinux label that only this container may use; without it, SELinux stops the container from reading a file in your home folder. The command `valkey-server /usr/local/etc/valkey/valkey.conf` tells Valkey to read that file, so `CONFIG GET maxmemory` returns 64 MiB as `67108864` bytes.

## The shell driver

The `shell` driver does not store anything itself. It runs your commands: `store` gets the value on standard input, `lookup` prints it, `list` prints the IDs and `delete` removes one. Podman sets the variable `SECRET_ID` for each command. In single quotes your shell leaves `$SECRET_ID` alone, so Podman receives the text and fills in the ID later. With double quotes the shell would replace it with an empty string, and the commands would point at the folder instead of a file.

## The secret as a variable

`--secret beacon-password-145,type=env,target=VALKEY_PASSWORD` puts the value into the variable `VALKEY_PASSWORD`. `podman inspect` shows it as `VALKEY_PASSWORD=*******`. `sh -c` passes the variable to `valkey-server --requirepass`, and `exec` replaces the shell with Valkey, so Valkey runs as the main process.

## How the checks look

- `env-file` reads `~/beacon-145/beacon.env` and the environment of `beacon-145` for both settings.
- `config-mount` checks the bind mount of `~/beacon-145/valkey.conf`, that it is read-only, and that Valkey reports `maxmemory` as `67108864`.
- `shell-secret` checks the driver name, that its `store` command writes into `~/beacon-145/secrets`, the exact value, and the file named after the secret ID.
- `password-required` checks `VALKEY_PASSWORD=*******`, that no variable holds the password in plain text, that `ping` without the password gets `NOAUTH`, and that `ping` with it gets `PONG`.
