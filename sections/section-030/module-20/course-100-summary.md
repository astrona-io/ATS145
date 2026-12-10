# Summary

An env file holds one `KEY=value` line per variable, and `--env-file` sets them all in the container. Podman skips empty lines and lines that start with `#`, takes the value of a bare name from your own shell, and keeps quotes as part of the value. The values are visible in `podman inspect`, so an env file is for plain settings only.

A single configuration file can be mounted with `-v host-path:container-path:ro,Z`. `ro` makes it read-only inside the container, and `Z` gives it the SELinux label that lets only this container read it. A program reads its configuration file when it starts, so a change on the host needs a restart of the container.

A secret driver decides where Podman keeps secret values. The `file` driver, the default, keeps them in a file only you can read. The `pass` driver encrypts them with GPG. The `shell` driver runs your own `store`, `lookup`, `list` and `delete` commands, with the ID in the variable `SECRET_ID`. `podman secret create --env` reads the value from a shell variable.

A secret reaches the container as a read-only file under `/run/secrets/` by default, or as a variable with `type=env,target=NAME`. `podman inspect` shows such a variable as `*******`. `--replace` changes the value for new containers only.

Key facts to remember:

- Settings in env files, configuration in read-only mounts, passwords in secrets.
- Put shell driver options in single quotes so Podman fills in `$SECRET_ID`.
- Prefer a secret file over a variable when the program can read one.

<!-- astrona:playground:destroy -->
