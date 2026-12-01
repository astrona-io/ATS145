# Create And Manage Secrets

The PostgreSQL image reads its password from the variable `POSTGRES_PASSWORD`. Pass it with `-e`, and anyone who can run `podman inspect` on your machine can read it:

```sh
podman run -d --name plain -e POSTGRES_PASSWORD=Orbit-Secret docker.io/library/postgres:18.7-alpine
podman inspect plain --format '{{range .Config.Env}}{{.}}{{"\n"}}{{end}}' | grep PASSWORD
```

```text
POSTGRES_PASSWORD=Orbit-Secret
```

The password is also in your shell history and in the environment of every process in the container. A secret keeps it out of all three places. Remove the test container before you go on:

```sh
podman rm -f plain
```

## Create a secret

`podman secret create` takes a name and a file with the secret value. A `-` in place of the file reads the value from standard input:

```sh
printf 'Orbit-Secret' | podman secret create cargo-db-password -
```

```text
dce0ec7ec4149d223120e50c5
```

Podman prints the ID of the new secret. `printf` is used instead of `echo` because `echo` adds a new line at the end, and the new line would become part of the password. To read the value from a file instead, give the path: `podman secret create cargo-db-password ./password.txt`.

## List and inspect secrets

```sh
podman secret ls
```

```text
ID                         NAME               DRIVER      CREATED                 UPDATED
dce0ec7ec4149d223120e50c5  cargo-db-password  file        Less than a second ago  Less than a second ago
```

The driver `file` keeps the value in a file in your own store, readable only by you. `podman secret inspect` shows the details but not the value. Only with `--showsecret` does it print the value:

```sh
podman secret inspect cargo-db-password --format '{{.Spec.Name}} {{.Spec.Driver.Name}}'
podman secret inspect --showsecret cargo-db-password --format '{{.SecretData}}'
```

```text
cargo-db-password file
Orbit-Secret
```

`--showsecret` exists so that you can check a value. Your own user can read it; other users cannot, because the secret is in your own store.

## Remove a secret

`podman secret rm` removes a secret and prints its ID:

```sh
podman secret rm cargo-db-password
```

```text
dce0ec7ec4149d223120e50c5
```

A secret has no tag or version. To change the value, remove the secret and create it again, or use `podman secret create --replace`. A running container keeps the value it got at start, so recreate the container afterwards.

A password in `-e` shows in `podman inspect`, in your shell history and in the container's environment. A secret stores the value once, in your own store; `podman secret ls` and `podman secret inspect` show it only by name, and only `--showsecret` reveals the value.

## Common pitfalls

> [!WARNING]
> - `echo password | podman secret create ...` stores a new line at the end of the password. Use `printf`.
> - A file you created for `podman secret create` still holds the password. Delete it when you are done.
> - `sudo podman secret ls` lists root's secrets, not yours.
