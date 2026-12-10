# Build An Image With Buildah Commands Only

You start as `student` on a Fedora 45 machine with Podman and Buildah installed. The image `docker.io/library/busybox:1.37.0` is in your store. The team wants a small status image for the `beacon` service, built step by step with Buildah commands and no Containerfile.

1. The image `localhost/beacon-145:1.0` is built on `docker.io/library/busybox:1.37.0` and holds the file `/beacon.txt` with the text `Beacon 145 online`.
2. The image runs `cat /beacon.txt` by default (the exec form `["cat", "/beacon.txt"]`), sets the environment variable `BEACON_MODE=orbit`, has the label `org.opencontainers.image.title=beacon-145` and exposes port `8145`.
3. No Buildah working container is left in your store.

Work as `student`, not as root. Do not write a Containerfile and do not pull another image.
