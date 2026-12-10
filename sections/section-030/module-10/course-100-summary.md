# Summary

A password passed with `-e` is visible in `podman inspect`, in your shell history and in the environment of every process in the container. A Podman secret stores the value once, in your own store.

`printf 'value' | podman secret create name -` creates a secret from standard input, and `podman secret create name file` from a file; `printf` avoids a new line at the end of the value. `podman secret ls` lists secrets, `podman secret inspect` shows their details without the value, `--showsecret` adds the value, and `podman secret rm` removes a secret. A running container keeps the value it got at start.

`podman run --secret name` puts the secret into the container as the read-only file `/run/secrets/name`. The PostgreSQL image reads its password from that file when `POSTGRES_PASSWORD_FILE` points to it. `--secret name,type=env,target=VAR` puts the value into a variable instead, which `podman inspect` shows as `*******`.

Key facts to remember:

- `podman inspect` shows a secret's name, never its value.
- PostgreSQL trusts connections over `127.0.0.1` inside its container; test a password on another address.
- Prefer a secret file over a variable when the program can read one.

<!-- astrona:playground:destroy -->
