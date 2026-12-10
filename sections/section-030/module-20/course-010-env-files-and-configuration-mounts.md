# Env Files And Configuration Mounts

You want to run a cache called `beacon` with two settings, `BEACON_MODE` and `BEACON_REGION`, and a limit on how much memory Valkey may use. With `-e`, each setting is one more flag on a long command line. You would type it again every time you recreate the container, and one typo changes the setting. This page moves the settings into files that you keep next to each other.

## Settings in an env file

An env file is a text file with one environment variable per line, written as `KEY=value`. `podman run --env-file` reads it and sets every variable in the container.

```sh
mkdir -p ~/beacon
```

Save this as `~/beacon/beacon.env`:

```
# Settings for the beacon cache
BEACON_MODE=orbit
BEACON_REGION=north
```

Start it:

```sh
podman run --rm --env-file ~/beacon/beacon.env docker.io/library/busybox:1.37.0 env
```

The output holds the two settings among the variables the image sets itself (shortened):

```text
BEACON_MODE=orbit
BEACON_REGION=north
```

Podman follows a few rules when it reads the file:

- An empty line is skipped.
- A line that starts with `#` is a comment and is skipped.
- A line with only a name, such as `BEACON_TOKEN`, takes the value from your own shell. If your shell has no such variable, the container does not get it either.
- Quotes are not removed. `BEACON_NOTE="two words"` sets a value that starts and ends with a quote character.

## What inspect shows

The values in an env file are not hidden. Podman stores them with the container, and `podman inspect` prints them:

```sh
podman run -d --name beacon --env-file ~/beacon/beacon.env docker.io/library/busybox:1.37.0 sleep 600
podman inspect beacon --format '{{range .Config.Env}}{{.}}{{"\n"}}{{end}}' | grep BEACON
podman rm -f -t0 beacon
```

```text
BEACON_MODE=orbit
BEACON_REGION=north
```

So an env file is the right place for plain settings, and the wrong place for a password. Anyone who can run `podman inspect` on your machine can read every line of it.

## A configuration file from the host

Many programs read their settings from a configuration file instead of variables. Valkey reads a file whose path you give to `valkey-server`. You can write that file on the host and mount it into the container with `-v`. A mount of a single file works like a mount of a folder: the path on the left is on the host, the path on the right is inside the container.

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
```

The text after the second colon holds two options:

- `ro` mounts the file read-only. The container can read it but not change it.
- `Z` gives the file an SELinux label that only this container may use. SELinux is the security layer of Fedora that decides which process may read which file. Without a label, it stops the container from reading a file in your home folder.

Ask Valkey which limit it uses:

```sh
podman exec beacon valkey-cli config get maxmemory
podman exec beacon valkey-cli config get maxmemory-policy
```

```text
maxmemory
67108864
maxmemory-policy
allkeys-lru
```

Valkey reports the limit in bytes: 64 MiB is `67108864` bytes. Now look at the label on the host file:

```sh
ls -Z ~/beacon/valkey.conf
```

```text
system_u:object_r:container_file_t:s0:c615,c853 /home/student/beacon/valkey.conf
```

The type is now `container_file_t`, the type containers may read. The two numbers at the end differ on your machine; they tie the file to this one container.

![Diagram: The env file and the configuration file reach the container beacon](images/config-into-container.svg)

## Read-only means read-only

Try to change the file from inside the container:

```sh
podman exec beacon sh -c 'echo "maxmemory 1gb" > /usr/local/etc/valkey/valkey.conf'
```

```text
sh: can't create /usr/local/etc/valkey/valkey.conf: Read-only file system
```

A change to the settings must come from the host. Edit `~/beacon/valkey.conf` on the host and change `64mb` to `128mb`, then restart the container so that Valkey reads the file again:

```sh
podman restart beacon
podman exec beacon valkey-cli config get maxmemory
```

```text
maxmemory
134217728
```

Remove the container before you go on, and keep the two files:

```sh
podman rm -f beacon
```

You now have the plain settings and the configuration file in files you can keep and edit. The password is still missing, and it belongs in neither file.

## Common pitfalls

> [!WARNING]
> - Quotes in an env file become part of the value. Write `KEY=value`, not `KEY="value"`.
> - Values from an env file are visible in `podman inspect`. Never put a password in one.
> - Without `Z`, SELinux stops the container from reading a file in your home folder.
> - Valkey reads its configuration file only when it starts. Restart the container after you edit the file.
