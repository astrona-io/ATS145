# .containerignore And Build Arguments

A project folder often holds more than the image needs: drafts, log files, notes. `COPY .` copies the whole build context, so all of it lands in the image. And a value such as a version number often changes from one build to the next, so writing it into the Containerfile means editing the file each time. This part solves both.

## The problem with COPY .

Create a folder with a page, a drafts folder and a log file:

```sh
mkdir -p ~/site/drafts
cd ~/site
echo '<h1>Beacon online</h1>' > index.html
echo '<h1>Not ready</h1>' > drafts/next.html
echo 'build ok' > build.log
```

Save this as `~/site/Containerfile`:

```dockerfile
FROM docker.io/library/nginx:1.30.8-alpine
ARG VERSION=1.0
LABEL org.opencontainers.image.version=$VERSION
RUN echo "$VERSION" > /usr/share/nginx/html/version.txt
COPY . /usr/share/nginx/html/
```

The `ARG` and `LABEL` lines are explained below. Build it:

```sh
podman build -t site:1.0 .
```

Then check the result. List the web folder inside the image:

```sh
podman run --rm localhost/site:1.0 ls -a /usr/share/nginx/html
```

```text
.
..
50x.html
Containerfile
build.log
drafts
index.html
version.txt
```

The drafts, the log and even the Containerfile are now in the image and served by the web server.

## Leave files out with .containerignore

A `.containerignore` file in the build context lists the paths that the build must not see, one pattern per line. `*` matches any characters in a name. Podman also reads a file named `.dockerignore` when no `.containerignore` exists.

Save this as `~/site/.containerignore`:

```text
drafts/
*.log
Containerfile
.containerignore
```

Listing `Containerfile` does not stop the build: Podman still reads it to know the steps, but `COPY .` no longer copies it. Build it:

```sh
podman build -t site:1.0 .
```

Then check the result:

```sh
podman run --rm localhost/site:1.0 ls -a /usr/share/nginx/html
```

```text
.
..
50x.html
index.html
version.txt
```

Only the files the image needs are left. A smaller build context is also faster to send, and a change to an ignored file no longer makes the `COPY` step run again.

## Build arguments

A build argument is a variable that exists only while the image is built. `ARG VERSION=1.0` declares the argument `VERSION` with the default value `1.0`. Later steps use it as `$VERSION`. In the Containerfile above, `LABEL` writes the version into the image settings as a label, a name and value pair, and `RUN` writes it into a file.

`--build-arg` sets the value for one build. Build version 2.0:

```sh
podman build --build-arg VERSION=2.0 -t site:2.0 .
```

Then check the result. Steps 2 and 3 come from the cache, but step 4 runs again, because the value it uses changed:

```text
STEP 2/5: ARG VERSION=1.0
--> Using cache ...
STEP 3/5: LABEL org.opencontainers.image.version=$VERSION
--> Using cache ...
STEP 4/5: RUN echo "$VERSION" > /usr/share/nginx/html/version.txt
--> ...
STEP 5/5: COPY . /usr/share/nginx/html/
COMMIT site:2.0
```

Read the label and the file:

```sh
podman image inspect localhost/site:2.0 --format '{{index .Labels "org.opencontainers.image.version"}}'
podman run --rm localhost/site:2.0 cat /usr/share/nginx/html/version.txt
```

Both print `2.0`. A build without `--build-arg` uses the default and prints `1.0`.

A build argument is not the same as `ENV`. `ENV` sets a variable that stays in the image and in every container made from it. `ARG` is gone once the build ends.

## Build arguments are not secret

`podman history` shows the value of a build argument next to every `RUN` step that uses it:

```sh
podman history --format '{{.CreatedBy}}' localhost/site:2.0
```

The line for the `RUN` step starts with `|1 VERSION=2.0`. Anyone who pulls the image can read it. Never pass a password or a token as a build argument.

## Common pitfalls

> [!WARNING]
> - `.containerignore` must sit at the top of the build context, next to the Containerfile. A copy in another folder is ignored.
> - An `ARG` line declares the argument only for the steps after it. A step above the `ARG` line sees an empty value.
> - Build argument values show in `podman history`. Pass passwords and tokens as build secrets instead.
