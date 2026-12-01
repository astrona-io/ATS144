---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Compare The Container User And The Host User — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Running with sudo

Symptom: `bridge-running` fails with "Root's container store has a container named bridge-144", or with "student has no container named bridge-144".

`sudo podman run` creates a root container in root's store. Remove it with `sudo podman rm -f bridge-144` and run the container again as yourself.

## Saving podman top without the descriptors

Symptom: `top-saved` fails with "The output has no USER and HUSER header".

`podman top bridge-144` prints the default columns, without `HUSER`. Run `podman top bridge-144 user huser` and save that output.

## Saving a UID instead of a name

Symptom: `root-mapped` fails although the file holds a number such as `1001`.

The task asks for the account name. Turn the UID into a name with `id -nu 1001`.

## Naming the container user

Symptom: `root-mapped` fails and the file holds `root`.

`root` is the user inside the container. The task asks for the host user, which is the `HUSER` of the `root` line.

## Stopping or recreating the container

Symptom: `bridge-running` or `top-saved` fails after the files were right.

The checks compare your files with the running container. Keep `bridge-144` running, and if you recreate it, save `top.txt` again.
