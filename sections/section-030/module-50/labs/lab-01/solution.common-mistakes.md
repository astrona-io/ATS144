---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Troubleshoot Two Broken Rootless Set-Ups — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## A range that overlaps another user

Symptom: `crew-subids` fails with "The range of crew-144 in /etc/subuid overlaps the range of another user".

Two users with the same subordinate IDs could reach each other's container files. Remove the line of `crew-144` with `sudo usermod --del-subuids <first>-<last> --del-subgids <first>-<last> crew-144` and add a free range.

## No podman system migrate

Symptom: `crew-full-map` fails with "The rootless user namespace of crew-144 still maps one UID only".

Run `sudo -iu crew-144 podman system migrate`.

## Running podman system migrate as student

Symptom: the map of `crew-144` still has one line.

Each user has their own rootless Podman. Run the command as `crew-144`.

## Looking for the port in your own store only

Symptom: `podman ps -a` shows no other container on port 8144, and `podman start bridge-144` still fails.

Check root's store with `sudo podman ps`, or find the process with `sudo ss -tlnp | grep 8144`.

## Recreating bridge-144 on another port

Symptom: `bridge-rootless` fails with "Container bridge-144 must publish container port 80 on host port 8144".

Keep `-p 8144:80` and free the port instead.
