# Building With A Containerfile Playground

This ungraded environment is a Fedora 45 virtual machine with SELinux enforcing and the pinned Podman 6.1.3. The learner works as `student`, who has a systemd user session and `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` preloaded in the rootless store. A root registry container answers on `localhost:5000` over plain HTTP. The guide in `docs/overview.md` holds a complete exercise. The configuration has no submission or grading fields. Runtime verification is pending.
