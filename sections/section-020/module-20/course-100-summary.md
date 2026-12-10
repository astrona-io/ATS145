# Summary

A named volume lives on one disk. A backup turns it into a file you can keep somewhere else and load back.

`podman volume export NAME -o FILE` writes every file of a volume into one tar archive, with the files at the top level. Without `-o`, the archive goes to standard output, where a pipe can compress it. The export works on a volume in use, but Podman does not pause the container, so stop containers whose data changes often. `podman volume import NAME FILE` unpacks an archive, plain or compressed, into a volume, and `-` reads it from standard input. The volume must exist first. The import replaces files with the same name and never deletes other files, so restore into a new, empty volume to get an exact copy and to test a backup.

A tmpfs mount, `--tmpfs /path:size=16m`, keeps files in memory. They are gone when the container stops, and without `size` the mount may grow to half of the machine's memory. `podman inspect` records it under `HostConfig.Tmpfs`, not under `Mounts`.

An image mount, `--mount type=image,source=IMAGE,destination=/path`, puts the files of an image into a container. An image built `FROM scratch` can hold only content, such as web pages, and ship it with a name and a tag. The mount is read-only unless you add `rw=true`, and such changes are lost with the container.

Key facts to remember:

- `tar -tvf FILE` lists an archive without unpacking it.
- `-v name:/path` always means a named volume, never an image.
- Remove a container with an image mount before you remove its image.

<!-- astrona:playground:destroy -->
