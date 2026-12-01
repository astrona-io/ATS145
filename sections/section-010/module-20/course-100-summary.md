# Summary

A container keeps its own files in a thin layer that is removed with the container. Data that must last goes into a mount.

A named volume is storage that Podman manages. `podman volume create`, `podman volume ls`, `podman volume inspect` and `podman volume rm` create, list, inspect and remove volumes, and `podman volume prune` removes every unused one. `-v name:/path` mounts a volume into a container and creates the volume when it does not exist. A rootless volume lives in `~/.local/share/containers/storage/volumes/`, and `podman volume rm` refuses while a container still uses it.

A bind mount shares a host folder: `-v ~/site:/path`. On an SELinux host, the container process (`container_t`) can only read files labelled `container_file_t`, so a folder in your home directory (`user_home_t`) is denied. `:Z` relabels the folder privately for one container, with that container's categories; `:z` relabels it for all containers, without categories. Options combine with commas, for example `:ro,Z` for a read-only, private mount.

Key facts to remember:

- `podman inspect` lists every mount under `Mounts`, with the type `volume` or `bind`.
- `ls -Z` shows SELinux labels.
- Never relabel a system folder such as `/home` or `/etc`.

<!-- astrona:playground:destroy -->
