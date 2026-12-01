# Give A Database Its Password As A Secret

You start as `student` on a Fedora 45 machine with Podman installed. The image `docker.io/library/postgres:18.7-alpine` is in your store. The team needs a PostgreSQL database whose password never appears on a command line or in `podman inspect`.

1. The secret `cargo-db-password-145` holds exactly `Orbit-145-Secret`, with no new line at the end.
2. The container `cargo-145` runs from `docker.io/library/postgres:18.7-alpine`, receives the secret as the file `/run/secrets/cargo-db-password-145`, and PostgreSQL reads its password from that file.
3. PostgreSQL in `cargo-145` accepts the user `postgres` with the password `Orbit-145-Secret` over the network and refuses a wrong password.

Work as `student`. No environment variable of `cargo-145` may hold the password.
