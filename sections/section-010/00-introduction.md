# Building Images And Keeping Data

Running images that other people built gets you far, but sooner or later you need your own: your own web page, your own program, your own settings. And a container loses every file it wrote as soon as you remove it, so a database needs a place to keep its data that outlives the container. Last, many programs need a password, and that password should not sit in plain text in your commands.

This section covers these three needs. You write a Containerfile, build an image from it with `podman build`, tag it and push it to a registry. Then you keep data outside the container in volumes and bind mounts, and label bind mounts correctly for SELinux. Last, you store a password as a Podman secret and hand it to a database.

## What you will learn

The section moves from building an image to running it with data and a password:

- **Building With A Containerfile.** Write a small web page and a Containerfile, build the image with `podman build`, tag it and push it to a registry.
- **Volumes And Bind Mounts.** Keep data in a named volume, share a host folder with a bind mount, and use `:z` and `:Z` so SELinux lets the container read the folder.
- **Secrets.** Store a password with `podman secret create` and give it to a PostgreSQL database as a file, not as a plain environment variable.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine with SELinux turned on, where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- write a Containerfile with `FROM` and `COPY` and build an image from it;
- tag an image with a registry name and push it;
- create, list and remove volumes, and mount a volume or a host folder into a container;
- choose between `:z` and `:Z` for a bind mount on an SELinux host;
- create, list and remove secrets, and explain why a secret is safer than an environment variable.
