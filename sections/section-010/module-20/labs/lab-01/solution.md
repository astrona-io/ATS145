---
title: Terminal walkthrough
order: 10
summary: Find the SELinux denial, then recreate bridge-145 with a private label on the bind mount and a named volume at /data.
---
# Serve A Host Folder On An SELinux Host — Solution

You solve this lab by recreating the container with two changed mounts. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

```sh
curl http://localhost:8145
podman inspect bridge-145 --format '{{range .Mounts}}{{.Type}} {{.Source}} {{.Destination}}{{"\n"}}{{end}}'
ls -Zd ~/site-145
```

`nginx` answers `403 Forbidden`. The container bind-mounts `/home/student/site-145`, and the folder has the type `user_home_t`, which a container may not read. Every check fails at this point.

## Step 2: create the volume

```sh
podman volume create logbook-145
```

## Step 3: recreate the container (checks `bind-mount-readable`, `private-label` and `data-volume`)

A mount cannot be changed on a running container, so remove it and run it again with `:Z` on the bind mount and the new volume:

```sh
podman rm -f bridge-145
podman run -d --name bridge-145 -p 8145:80 \
  -v /home/student/site-145:/usr/share/nginx/html:ro,Z \
  -v logbook-145:/data \
  docker.io/library/nginx:1.30.8-alpine
```

## Step 4: check the result

```sh
curl http://localhost:8145
ls -Zd ~/site-145
podman inspect bridge-145 --format '{{.MountLabel}}'
```

`curl` prints `<h1>Logbook 145 ready</h1>`. The folder now has the type `container_file_t` with the same categories as the container's mount label. The checks `bind-mount-readable`, `private-label` and `data-volume` pass.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
