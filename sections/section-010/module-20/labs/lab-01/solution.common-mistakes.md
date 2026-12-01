---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Fix A Permission Error On A Bind-Mounted Folder — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Opening the folder with chmod

Symptom: `safe-permissions` fails with "~/cargo-144/data must not be writable by every user".

`chmod 777` lets every user write. Set the mode back with `chmod 755 ~/cargo-144/data` (inside `podman unshare` if the folder no longer belongs to you) and give the folder to the container user instead.

## Running the container as root

Symptom: `cargo-exited-ok` fails with "Container cargo-144 must run as 1000:1000".

Dropping `--user 1000:1000` makes the write work, because container root owns the folder, but the task keeps the user. Recreate the container with `--user 1000:1000`.

## A plain chown

Symptom: `chown 1000:1000 ~/cargo-144/data` prints `Operation not permitted`.

A normal user cannot give a file to another UID. Run the command through `podman unshare`.

## sudo chown

Symptom: the container still fails with `Permission denied`.

`sudo chown 1000:1000` gives the folder to host UID 1000, which is not the UID that container UID 1000 maps to. Use `podman unshare chown`.

## A new container with other settings

Symptom: `cargo-exited-ok` fails with a message about the mount or the command.

If you recreate `cargo-144`, keep the image, `--user 1000:1000`, `-v ~/cargo-144/data:/data:Z` and the command `sh -c 'echo ready > /data/ready.txt'`.
