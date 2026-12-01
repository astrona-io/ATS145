---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Serve A Host Folder On An SELinux Host — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Using :z

Symptom: `curl` shows the page, but `private-label` fails.

`:z` gives the folder a shared label without categories. Recreate the container with `:Z`.

## Restarting instead of recreating

Symptom: every check fails and `curl` still answers `403 Forbidden`.

`podman restart bridge-145` keeps the old mounts. Remove the container and run it again with the new `-v` flags.

## Forgetting the port

Symptom: `bind-mount-readable` fails and `curl http://localhost:8145` cannot connect.

The new container needs `-p 8145:80` again.

## A typo in the volume name

Symptom: `data-volume` fails although the container has a volume at `/data`.

Podman created a new volume with the name you typed. Check `podman volume ls`, and recreate the container with `-v logbook-145:/data`.

## Changing SELinux

Symptom: the label check fails, or the machine no longer works as expected.

`setenforce 0` or `chcon` on the folder is not the fix and is not allowed by the task. Use the `:Z` option, which sets the right label for you.
