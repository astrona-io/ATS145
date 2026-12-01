---
learning_objectives:
- Store a password as a Podman secret and give it to a container
---
# Playground Guide: Secrets

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. The images `docker.io/library/postgres:18.7-alpine` and `docker.io/library/busybox:1.37.0` are in your store. Keep this shell open while you work through the pages of the module.

## Create and inspect a secret

```sh
printf 'Orbit-Secret' | podman secret create cargo-db-password -
podman secret ls
podman secret inspect cargo-db-password
podman secret inspect --showsecret cargo-db-password --format '{{.SecretData}}'
```

## Read a secret file in a container

```sh
podman run --rm --secret cargo-db-password docker.io/library/busybox:1.37.0 cat /run/secrets/cargo-db-password
podman run --rm --secret cargo-db-password,target=db.txt,mode=0400 docker.io/library/busybox:1.37.0 ls -l /run/secrets/
podman run --rm --secret cargo-db-password,type=env,target=DB_PASSWORD docker.io/library/busybox:1.37.0 sh -c 'echo $DB_PASSWORD'
```

## Give the password to PostgreSQL

```sh
podman run -d --name cargo \
  --secret cargo-db-password \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/cargo-db-password \
  docker.io/library/postgres:18.7-alpine
podman logs cargo
podman exec cargo sh -c 'PGPASSWORD=Orbit-Secret psql -h $(hostname -i) -U postgres -tAc "select 1"'
podman exec cargo sh -c 'PGPASSWORD=wrong psql -h $(hostname -i) -U postgres -tAc "select 1"'
podman inspect cargo --format '{{json .Config.Secrets}}'
```

Compare with a plain variable:

```sh
podman run -d --name plain -e POSTGRES_PASSWORD=Orbit-Secret docker.io/library/postgres:18.7-alpine
podman inspect plain --format '{{range .Config.Env}}{{.}}{{"\n"}}{{end}}' | grep PASSWORD
podman rm -f plain cargo
podman secret rm cargo-db-password
```

## Common pitfalls

> [!WARNING]
> - `echo` adds a new line to the secret value; use `printf`.
> - A connection over `127.0.0.1` in the PostgreSQL container needs no password.
