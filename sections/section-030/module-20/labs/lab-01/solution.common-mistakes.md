---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Configure A Cache With An Env File, A Configuration File And A Shell Secret — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Quotes in the env file

Symptom: `env-file` fails, although the file looks right.

Podman keeps quotes as part of the value. `BEACON_MODE="orbit"` sets the value `"orbit"`, with the quotes. Write `BEACON_MODE=orbit`.

## Forgetting the Z option

Symptom: `config-mount` fails, and `podman ps -a` shows that `beacon-145` has exited.

SELinux blocks the container from reading a file in your home folder. Remove the container and run it again with `:ro,Z` on the mount.

## Double quotes around the driver options

Symptom: `podman secret create` fails, or `shell-secret` fails.

In double quotes, your shell replaces `$SECRET_ID` with an empty string before Podman sees it. Remove the secret with `podman secret rm`, then create it again with the options in single quotes.

## Creating the secret with echo

Symptom: `shell-secret` fails, and Valkey refuses `Beacon-145-Pass`.

`echo` adds a new line, which becomes part of the secret. Create the secret with `printf` and recreate the container.

## Replacing the secret while the container runs

Symptom: `password-required` fails after you changed the secret.

A container keeps the value it got when it was created. Remove `beacon-145` and run it again.

## Passing the password with -e

Symptom: `password-required` fails.

`-e VALKEY_PASSWORD=...` shows the password in plain text in `podman inspect`. Use `--secret beacon-password-145,type=env,target=VALKEY_PASSWORD`.
