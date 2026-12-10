---
title: Terminal walkthrough
order: 10
summary: Create the secret with printf, then start PostgreSQL with --secret and POSTGRES_PASSWORD_FILE.
---
# Give A Database Its Password As A Secret — Solution

You solve this lab with one secret and one container. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

```sh
podman secret ls
podman ps -a
```

Both lists are empty. Every check fails at this point.

## Step 2: create the secret (check `secret-created`)

`printf` writes the password without a new line at the end:

```sh
printf 'Orbit-145-Secret' | podman secret create cargo-db-password-145 -
podman secret inspect --showsecret cargo-db-password-145 --format '{{.SecretData}}'
```

The second command prints `Orbit-145-Secret`. The check `secret-created` passes.

## Step 3: start PostgreSQL with the secret (checks `db-uses-secret` and `password-works`)

```sh
podman run -d --name cargo-145 \
  --secret cargo-db-password-145 \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/cargo-db-password-145 \
  docker.io/library/postgres:18.7-alpine
```

Wait a few seconds until the database is ready:

```sh
podman exec cargo-145 pg_isready -h 127.0.0.1 -U postgres
```

It prints `127.0.0.1:5432 - accepting connections` once PostgreSQL has started. The check `db-uses-secret` passes.

## Step 4: test the password

A connection over `127.0.0.1` needs no password in this image, so test on the container's own address:

```sh
podman exec cargo-145 sh -c 'PGPASSWORD=Orbit-145-Secret psql -h $(hostname -i) -U postgres -tAc "select 1"'
podman exec cargo-145 sh -c 'PGPASSWORD=wrong psql -h $(hostname -i) -U postgres -tAc "select 1"'
```

The first command prints `1`; the second fails with `password authentication failed for user "postgres"`. The check `password-works` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
