---
learning_objectives:
- Configure a container with an env file, a read-only configuration file and a secret from the shell driver
---
# Playground Guide: Env Files, Config Mounts And Secret Drivers

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. The images `docker.io/valkey/valkey:9.2.1-alpine` and `docker.io/library/busybox:1.37.0` are in your store. Keep this shell open while you work through the pages of the module.

## Read settings from an env file

```sh
mkdir -p ~/beacon
```

Save this as `~/beacon/beacon.env`:

```
# Settings for the beacon cache
BEACON_MODE=orbit
BEACON_REGION=north
```

Run a container with it and look at the result:

```sh
podman run --rm --env-file ~/beacon/beacon.env docker.io/library/busybox:1.37.0 env
```

## Mount a configuration file

Save this as `~/beacon/valkey.conf`:

```
maxmemory 64mb
maxmemory-policy allkeys-lru
```

Start it:

```sh
podman run -d --name beacon \
  -v ~/beacon/valkey.conf:/usr/local/etc/valkey/valkey.conf:ro,Z \
  docker.io/valkey/valkey:9.2.1-alpine valkey-server /usr/local/etc/valkey/valkey.conf
podman exec beacon valkey-cli config get maxmemory
ls -Z ~/beacon/valkey.conf
podman rm -f beacon
```

## Store a secret with the shell driver

```sh
mkdir -p ~/beacon/secrets
chmod 700 ~/beacon/secrets
printf 'Beacon-Pass' | podman secret create --driver shell \
  --driver-opts 'list=ls /home/student/beacon/secrets,lookup=cat /home/student/beacon/secrets/$SECRET_ID,store=cat > /home/student/beacon/secrets/$SECRET_ID,delete=rm /home/student/beacon/secrets/$SECRET_ID' \
  beacon-password -
podman secret ls
ls ~/beacon/secrets
```

## Give the secret to Valkey as a variable

```sh
podman run -d --name beacon \
  --env-file ~/beacon/beacon.env \
  -v ~/beacon/valkey.conf:/usr/local/etc/valkey/valkey.conf:ro,Z \
  --secret beacon-password,type=env,target=VALKEY_PASSWORD \
  docker.io/valkey/valkey:9.2.1-alpine \
  sh -c 'exec valkey-server /usr/local/etc/valkey/valkey.conf --requirepass "$VALKEY_PASSWORD"'
podman exec beacon valkey-cli ping
podman exec beacon valkey-cli -a Beacon-Pass --no-auth-warning ping
podman inspect beacon --format '{{range .Config.Env}}{{.}}{{"\n"}}{{end}}'
```

## Clean up

```sh
podman rm -f beacon
podman secret rm beacon-password
rm -rf ~/beacon
```

## Common pitfalls

- Quotes in an env file become part of the value.
- Without `Z` on the mount, SELinux stops the container from reading the file.
- Put the shell driver options in single quotes, so Podman fills in `$SECRET_ID`.
- A container keeps the secret value it got when it was created.
