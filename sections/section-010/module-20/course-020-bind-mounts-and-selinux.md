# Bind Mounts And SELinux

You are working on a web page and want to see each change at once, without a rebuild. A named volume does not help here: its folder is hidden in the Podman store. A bind mount shares a folder you choose, such as `~/site`, with the container. Every change you make in the folder shows up inside the container right away.

## Mount a host folder

A bind mount uses the same `-v` flag as a volume, but the part before the colon is a path that starts with `/` or `~`:

```sh
mkdir -p ~/site
echo '<h1>Logbook</h1>' > ~/site/index.html
podman run --rm -v ~/site:/usr/share/nginx/html docker.io/library/nginx:1.30.8-alpine cat /usr/share/nginx/html/index.html
```

```text
cat: can't open '/usr/share/nginx/html/index.html': Permission denied
```

The file is there, and `student` owns it, yet the container cannot read it. The reason is SELinux.

## Why SELinux says no

SELinux gives every file and every process a label. `ls -Z` shows the label of a file:

```sh
ls -Zd ~/site
```

```text
unconfined_u:object_r:user_home_t:s0 /home/student/site
```

The type in the label is `user_home_t`: a file in a home directory. A container process runs with the type `container_t`, and the SELinux policy allows `container_t` to read files of the type `container_file_t`, not `user_home_t`. This rule keeps a container that breaks out of its own files away from the rest of your home directory.

## Relabel with :z or :Z

You fix this with an option at the end of the `-v` flag. Podman then relabels the folder and everything in it before the container starts:

```sh
podman run --rm -v ~/site:/usr/share/nginx/html:Z docker.io/library/nginx:1.30.8-alpine cat /usr/share/nginx/html/index.html
ls -Zd ~/site
```

```text
<h1>Logbook</h1>
system_u:object_r:container_file_t:s0:c265,c718 /home/student/site
```

The type is now `container_file_t`. The end of the label, `c265,c718`, is a pair of categories. Podman gives every container its own random pair, and the container's process can only read files with the same pair. `:Z` (upper case) means private: only this one container may use the folder.

`:z` (lower case) means shared. Podman sets the type without categories, so every container may use the folder:

```sh
podman run --rm -v ~/site:/usr/share/nginx/html:z docker.io/library/nginx:1.30.8-alpine ls /usr/share/nginx/html
ls -Zd ~/site
```

```text
index.html
system_u:object_r:container_file_t:s0 /home/student/site
```

The label ends in `s0` with no categories. Use `:z` when several containers share a folder, and `:Z` when one container owns it.

![Diagram: the folder ~/site starts with the label user_home_t, which the container process cannot read; with :Z it gets container_file_t plus the categories of one container, so only that container can read it; with :z it gets container_file_t without categories, so every container can read it](images/selinux-labels.svg)

The drawing compares the three labels and which containers may read the folder.

## Read-only mounts

Options are separated by commas. A web server only needs to read its pages, so add `ro` as well:

```sh
podman run -d --name site -p 8080:80 -v ~/site:/usr/share/nginx/html:ro,Z docker.io/library/nginx:1.30.8-alpine
```

The container can read the folder but not change it. You still change the files on your side, and `nginx` serves each change at once.

## Combine a bind mount and a volume

One container can have several mounts. A common pattern is a bind mount for the files you edit and a named volume for the data the program writes, for example `-v ~/site:/usr/share/nginx/html:ro,Z -v logbook:/data`. `podman inspect` lists both under `Mounts`, with the type `bind` or `volume`.

A bind mount shares a folder of your own with a container, and SELinux blocks it until the folder has the type `container_file_t`. `:Z` gives the folder a private label for one container, `:z` a shared label for all containers, and `ro` keeps the container from writing.

## Common pitfalls

> [!WARNING]
> - Never use `:z` or `:Z` on a system folder such as `/home`, `/etc` or `/usr`. Podman relabels everything below it, and the host may stop working.
> - With `:Z`, a second container cannot read the folder, because its categories differ. Use `:z` for a shared folder.
> - Turning SELinux off is not the fix. The label options solve the problem and keep the protection.
