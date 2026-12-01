---
title: Why it works
order: 20
summary: How the secret reaches PostgreSQL as a file, why the password is tested off 127.0.0.1 and what the checks look at.
---
# Give A Database Its Password As A Secret — Why It Works

This page explains the path of the password and how the grader tests it.

## From the store to the file

`podman secret create cargo-db-password-145 -` reads the value from standard input and stores it in the store of `student`. `printf` sends the password without a new line; `echo` would add one, and the secret would no longer hold exactly the password.

`--secret cargo-db-password-145` puts the value into the container as the read-only file `/run/secrets/cargo-db-password-145`. The variable `POSTGRES_PASSWORD_FILE` holds only that path. On its first start, the PostgreSQL image reads the file and sets the password of the user `postgres`.

## Why nothing shows the password

The password never appears on your command line, so it is not in your shell history. `podman inspect cargo-145` lists the secret under `Config.Secrets` by name and ID, and the environment holds only the path. `type=env` would put the password into a variable, which the task does not allow.

## Why the test avoids 127.0.0.1

The PostgreSQL image trusts every connection over `127.0.0.1` and `::1` inside the container and asks for no password there. Any other address uses `scram-sha-256` password checks. `hostname -i` prints the container's own network address, so the test connection goes through the password check.

## How the checks look

- `secret-created` reads the secret with `--showsecret` and compares the value with `Orbit-145-Secret`.
- `db-uses-secret` checks that `cargo-145` runs from the pinned image, gets the secret, has `POSTGRES_PASSWORD_FILE` pointing to the file, and that no variable holds the password.
- `password-works` logs in on the container's network address with the right password, and makes sure a wrong one is refused.
