---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Give A Database Its Password As A Secret — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Creating the secret with echo

Symptom: `secret-created` fails, although `--showsecret` seems to print the right password.

`echo` adds a new line, which becomes part of the secret. Remove the secret, create it again with `printf`, then recreate the container.

## Passing the password with -e

Symptom: `db-uses-secret` fails.

`-e POSTGRES_PASSWORD=...` or `--secret ...,type=env,target=POSTGRES_PASSWORD` puts the password into an environment variable. Use `--secret cargo-db-password-145` and `-e POSTGRES_PASSWORD_FILE=/run/secrets/cargo-db-password-145`.

## A wrong path in POSTGRES_PASSWORD_FILE

Symptom: `cargo-145` exits at once, and `podman logs cargo-145` shows that the file cannot be read.

The path must be `/run/secrets/` followed by the secret name. Remove the container and run it again with the right path.

## Changing the secret after the first start

Symptom: `password-works` fails after you recreated the secret.

PostgreSQL sets the password only when its data folder is empty. Remove `cargo-145` and run it again, so it starts with a fresh data folder.

## Testing over 127.0.0.1

Symptom: any password seems to work.

Connections over `127.0.0.1` need no password in this image. Test with `-h $(hostname -i)`.
