# Configure A Cache With An Env File, A Configuration File And A Shell Secret

You start as `student` on a Fedora 45 machine with Podman installed. The image `docker.io/valkey/valkey:9.2.1-alpine` is in your store. No file, secret or container for the beacon cache exists yet. The team wants the cache settings in files and the cache password in a secret that their own scripts store in `~/beacon-145/secrets`.

1. `~/beacon-145/beacon.env` holds the lines `BEACON_MODE=orbit` and `BEACON_REGION=north`, and the container `beacon-145` gets both variables from that file.
2. `~/beacon-145/valkey.conf` holds the line `maxmemory 64mb`. It is mounted read-only at `/usr/local/etc/valkey/valkey.conf` in `beacon-145`, and Valkey runs with that file.
3. The secret `beacon-password-145` holds exactly `Beacon-145-Pass`, with no new line at the end. It uses the `shell` driver, which keeps each value in `~/beacon-145/secrets` as a file named after the secret ID.
4. `beacon-145` runs from `docker.io/valkey/valkey:9.2.1-alpine`, gets the secret as the variable `VALKEY_PASSWORD`, and Valkey refuses commands without the password `Beacon-145-Pass`.

Work as `student`. The password may appear only in the secret and its file in `~/beacon-145/secrets`.
