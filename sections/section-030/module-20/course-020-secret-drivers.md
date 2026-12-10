# Secret Drivers

Your cache now has its settings and its configuration file, but it accepts every client without a password. The password must not go into the env file, and it must not go into the configuration file on disk in plain text. A Podman secret holds it instead. This page looks at where Podman keeps the secret value and how you choose that place.

## What a secret driver is

A secret driver is the part of Podman that stores and reads secret values. `podman secret create` hands the value to the driver, and `podman run` asks the driver for it. Podman ships with three drivers:

- `file` keeps the value in a file that only you can read. It is the default.
- `pass` keeps the value in a file encrypted with GPG, the encryption tool that the password manager `pass` uses.
- `shell` runs commands that you write, so your own scripts decide where the value goes.

Pick the driver with `--driver` when you create the secret.

## The file driver

Create a secret without `--driver`, and Podman uses the `file` driver:

```sh
printf 'Beacon-Pass' | podman secret create beacon-test -
command ls -l ~/.local/share/containers/storage/secrets/filedriver/
```

```text
total 4
-rw-------. 1 student student 53 Dec 10 08:23 secretsdata.json
-rw-r--r--. 1 student student  0 Dec 10 08:20 secretsdata.lock
```

The dates on your machine differ. The values of all your secrets sit in `secretsdata.json`. The mode `-rw-------` means only `student` can read it. The value is protected by file permissions, not by encryption. Remove the test secret:

```sh
podman secret rm beacon-test
```

## The pass driver

The `pass` driver encrypts each value with a GPG key. It needs a GPG key for your user and the `pass` tool set up first. This course does not set them up; if your team already uses `pass`, the same `--driver pass` option stores Podman secrets there.

## The shell driver

The `shell` driver stores nothing by itself. You give it four commands with `--driver-opts`:

- `store` saves a value. It gets the value on standard input.
- `lookup` prints a value.
- `list` prints the IDs of all stored values.
- `delete` removes a value.

Podman sets the variable `SECRET_ID` to the ID of the secret before it runs `store`, `lookup` or `delete`. Make a folder that only you can read, and keep the values there:

```sh
mkdir -p ~/beacon/secrets
chmod 700 ~/beacon/secrets
printf 'Beacon-Pass' | podman secret create --driver shell \
  --driver-opts 'list=ls /home/student/beacon/secrets,lookup=cat /home/student/beacon/secrets/$SECRET_ID,store=cat > /home/student/beacon/secrets/$SECRET_ID,delete=rm /home/student/beacon/secrets/$SECRET_ID' \
  beacon-password -
```

The options are in single quotes. Your shell then leaves `$SECRET_ID` alone, and Podman fills it in each time it runs a command. Look at the result:

```sh
podman secret ls
command ls -l ~/beacon/secrets
```

```text
ID                         NAME             DRIVER      CREATED                 UPDATED
5982d6b1f244b558300c14f1c  beacon-password  shell       Less than a second ago  Less than a second ago
total 4
-rw-r--r--. 1 student student 11 Dec 10 08:23 5982d6b1f244b558300c14f1c
```

The folder holds one file, named after the secret ID. Your ID differs. The file itself can be read by others, which is why the folder has mode `700`. `podman secret inspect` shows the commands, never the value:

```sh
podman secret inspect beacon-password --format '{{json .Spec.Driver.Options}}'
```

```text
{"delete":"rm /home/student/beacon/secrets/$SECRET_ID","list":"ls /home/student/beacon/secrets","lookup":"cat /home/student/beacon/secrets/$SECRET_ID","store":"cat > /home/student/beacon/secrets/$SECRET_ID"}
```

In a real team, `store` and `lookup` would call a tool that talks to a password vault. The idea stays the same: Podman runs your commands, and your commands decide where the value lives.

![Diagram: The three secret drivers and where each one keeps the value](images/secret-drivers.svg)

## A secret from an environment variable

`podman secret create` can also read the value from a variable in your shell. With `--env`, the last argument is the name of the variable, not a file:

```sh
export BEACON_TOKEN=Token-From-Env
podman secret create --env beacon-token BEACON_TOKEN
podman secret inspect --showsecret beacon-token --format '{{.SecretData}}'
podman secret rm beacon-token
unset BEACON_TOKEN
```

```text
Token-From-Env
```

This helps when a script already holds the value in a variable and you do not want to write it to a file.

## A secret as a file or as a variable

`podman run --secret` gives the value to the container in one of two ways:

- `type=mount`, the default, puts it in a read-only file under `/run/secrets/`.
- `type=env` puts it in an environment variable. `target=` names the variable.

Use a file when the program can read its password from a file. Many programs can only read a variable or a command line option, and Valkey is one of them: it takes its password with `--requirepass`. Give it the secret as the variable `VALKEY_PASSWORD`, and let a shell pass the variable on:

```sh
podman run -d --name beacon \
  --env-file ~/beacon/beacon.env \
  -v ~/beacon/valkey.conf:/usr/local/etc/valkey/valkey.conf:ro,Z \
  --secret beacon-password,type=env,target=VALKEY_PASSWORD \
  docker.io/valkey/valkey:9.2.1-alpine \
  sh -c 'exec valkey-server /usr/local/etc/valkey/valkey.conf --requirepass "$VALKEY_PASSWORD"'
```

`exec` replaces the shell with `valkey-server`, so Valkey runs as the main process of the container. Test the password:

```sh
podman exec beacon valkey-cli ping
podman exec beacon valkey-cli -a Beacon-Pass --no-auth-warning ping
```

```text
NOAUTH Authentication required.

PONG
```

Without the password, Valkey refuses. With it, Valkey answers `PONG`. `--no-auth-warning` hides the warning that `valkey-cli` prints when a password is on its command line. Now look at what `podman inspect` shows:

```sh
podman inspect beacon --format '{{range .Config.Env}}{{.}}{{"\n"}}{{end}}' | grep PASSWORD
```

```text
VALKEY_PASSWORD=*******
```

Podman hides the value of a secret variable. The settings from the env file stay visible, the password does not.

## Changing a secret

`--replace` swaps the value of an existing secret:

```sh
printf 'New-Pass' | podman secret create --replace --driver shell \
  --driver-opts 'list=ls /home/student/beacon/secrets,lookup=cat /home/student/beacon/secrets/$SECRET_ID,store=cat > /home/student/beacon/secrets/$SECRET_ID,delete=rm /home/student/beacon/secrets/$SECRET_ID' \
  beacon-password -
podman exec beacon valkey-cli -a Beacon-Pass --no-auth-warning ping
```

```text
1c6f32cc6a34cb9bd9c0f0f16
PONG
```

The running container still accepts the old password. A new value reaches only containers that you create after the change, so remove and recreate `beacon` to use it. Clean up when you are done:

```sh
podman rm -f beacon
podman secret rm beacon-password
rm -rf ~/beacon
```

`podman secret rm` runs your `delete` command, so the file in `~/beacon/secrets` is gone before you remove the folder. Your cache now gets its settings, its configuration file and its password each from the place that fits it.

## Common pitfalls

> [!WARNING]
> - In double quotes, your shell replaces `$SECRET_ID` with an empty string before Podman sees it. Put the driver options in single quotes.
> - The `shell` driver writes files with your default permissions. Keep them in a folder with mode `700`.
> - A secret as a variable is hidden in `podman inspect`, but every process in the container can read it. Prefer a file when the program supports one.
> - `--replace` does not change running containers. Recreate the container to use the new value.
