---
title: Terminal walkthrough
order: 10
summary: Write the env file and the Valkey configuration file, create the secret with the shell driver, then start beacon-145 with all three.
---
# Configure A Cache With An Env File, A Configuration File And A Shell Secret — Solution

You solve this lab with two files, one secret and one container. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

```sh
ls ~/beacon-145
podman secret ls
podman ps -a
```

The folder does not exist, and both lists are empty. Every check fails at this point.

## Step 2: write the env file

```sh
mkdir -p ~/beacon-145
```

Save this as `~/beacon-145/beacon.env`:

```
# Settings for the beacon cache
BEACON_MODE=orbit
BEACON_REGION=north
```

The check `env-file` passes once the container uses this file in Step 5.

## Step 3: write the Valkey configuration file

Save this as `~/beacon-145/valkey.conf`:

```
maxmemory 64mb
maxmemory-policy allkeys-lru
```

## Step 4: create the secret with the shell driver (check `shell-secret`)

Make the folder that holds the values, readable by `student` only:

```sh
mkdir -p ~/beacon-145/secrets
chmod 700 ~/beacon-145/secrets
```

Each driver option is a command. `$SECRET_ID` stays in single quotes, so Podman, not your shell, fills it in:

```sh
printf 'Beacon-145-Pass' | podman secret create --driver shell \
  --driver-opts 'list=ls /home/student/beacon-145/secrets,lookup=cat /home/student/beacon-145/secrets/$SECRET_ID,store=cat > /home/student/beacon-145/secrets/$SECRET_ID,delete=rm /home/student/beacon-145/secrets/$SECRET_ID' \
  beacon-password-145 -
podman secret ls
ls ~/beacon-145/secrets
```

`podman secret ls` shows `shell` in the `DRIVER` column, and the folder holds one file named after the secret ID. The check `shell-secret` passes.

## Step 5: start the cache (checks `env-file`, `config-mount` and `password-required`)

```sh
podman run -d --name beacon-145 \
  --env-file ~/beacon-145/beacon.env \
  -v ~/beacon-145/valkey.conf:/usr/local/etc/valkey/valkey.conf:ro,Z \
  --secret beacon-password-145,type=env,target=VALKEY_PASSWORD \
  docker.io/valkey/valkey:9.2.1-alpine \
  sh -c 'exec valkey-server /usr/local/etc/valkey/valkey.conf --requirepass "$VALKEY_PASSWORD"'
```

The checks `env-file` and `config-mount` pass.

## Step 6: test the password (check `password-required`)

```sh
podman exec beacon-145 valkey-cli ping
podman exec beacon-145 valkey-cli -a Beacon-145-Pass --no-auth-warning ping
podman exec beacon-145 valkey-cli -a Beacon-145-Pass --no-auth-warning config get maxmemory
```

The first command prints `NOAUTH Authentication required.`, the second prints `PONG`, and the third prints `maxmemory` and `67108864`. The check `password-required` passes.

## Step 7: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
