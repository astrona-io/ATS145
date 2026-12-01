# Use A Secret In A Container

A secret in the store does nothing on its own. A container gets a secret only when you name it with `--secret` on `podman run`. By default Podman puts the value in a file in the container, which is the safest form: it is not in the environment, and only the program that needs it reads it.

## A secret as a file

Create the secret again, then start PostgreSQL with it:

```sh
printf 'Orbit-Secret' | podman secret create cargo-db-password -
podman run -d --name cargo \
  --secret cargo-db-password \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/cargo-db-password \
  docker.io/library/postgres:18.7-alpine
```

`--secret cargo-db-password` makes the value available as the file `/run/secrets/cargo-db-password` in the container. The PostgreSQL image reads `POSTGRES_PASSWORD_FILE` as "read the password from this file", so the variable points it to the secret. The variable holds only a path, not the password.

Look at the file inside the container:

```sh
podman exec cargo ls -l /run/secrets/
```

```text
total 4
-r--r--r--    1 root     root            12 Dec  1 11:43 cargo-db-password
drwxr-xr-x    4 root     root           100 Dec  1 11:43 rhsm
```

The file is read-only. The `rhsm` folder is not yours: some systems add it to every container for Red Hat subscriptions, and on your machine it may be missing. The size and date differ too.

![Diagram: the secret cargo-db-password lives in the store of student; podman run --secret puts it into the container as the read-only file /run/secrets/cargo-db-password; the variable POSTGRES_PASSWORD_FILE holds only that path, and PostgreSQL reads the password from the file](images/secret-as-file.svg)

The drawing shows the path the password takes from your store to the database.

## Check that the password works

The PostgreSQL image trusts every connection from inside the container over `127.0.0.1` and asks for a password only on other addresses. To test the password, connect to the container's own network address:

```sh
podman exec cargo sh -c 'PGPASSWORD=Orbit-Secret psql -h $(hostname -i) -U postgres -tAc "select 1"'
podman exec cargo sh -c 'PGPASSWORD=wrong psql -h $(hostname -i) -U postgres -tAc "select 1"'
```

```text
1
psql: error: connection to server at "10.88.0.115", port 5432 failed: FATAL:  password authentication failed for user "postgres"
```

The right password returns `1`, the wrong one is refused. The address in the error differs on your machine.

## What podman inspect shows

```sh
podman inspect cargo --format '{{json .Config.Secrets}}'
podman inspect cargo --format '{{range .Config.Env}}{{.}}{{"\n"}}{{end}}' | grep POSTGRES
```

```text
[{"Name":"cargo-db-password","ID":"dce0ec7ec4149d223120e50c5","UID":0,"GID":0,"Mode":292}]
POSTGRES_PASSWORD_FILE=/run/secrets/cargo-db-password
```

`podman inspect` shows the name of the secret and the path, never the password. Mode `292` is `0444` written as a decimal number: read-only for everyone in the container.

## A secret as an environment variable

Some programs read a password only from a variable. `type=env` puts the secret into one, and `target=` names the variable:

```sh
podman run -d --name cargo-env \
  --secret cargo-db-password,type=env,target=POSTGRES_PASSWORD \
  docker.io/library/postgres:18.7-alpine
podman inspect cargo-env --format '{{range .Config.Env}}{{.}}{{"\n"}}{{end}}' | grep PASSWORD
```

```text
POSTGRES_PASSWORD=*******
```

`podman inspect` hides the value, and it is not on your command line. It is still in the environment of every process in the container, though, so a file is the better choice when the program can read one. The `--secret` flag also takes `uid=`, `gid=` and `mode=` to change the owner and mode of the file, and `target=` to change the file name.

Clean up:

```sh
podman rm -f cargo cargo-env
podman secret rm cargo-db-password
```

`--secret name` puts a secret into a container as the read-only file `/run/secrets/name`, and PostgreSQL reads it through `POSTGRES_PASSWORD_FILE`. `type=env` puts it into a variable instead. In both cases `podman inspect` shows the secret's name, never its value.

## Common pitfalls

> [!WARNING]
> - The PostgreSQL image reads `POSTGRES_PASSWORD_FILE` only when the data folder is empty. A container that already set up its data keeps the old password.
> - A connection over `127.0.0.1` inside the PostgreSQL container needs no password, so it proves nothing about the password.
> - Removing a secret that a container uses breaks the next start of that container.
