# Rootless Limits

A rootless container has only the rights of the user who starts it. That is its strength, and it also sets a few limits. A normal user cannot open the ports below 1024, cannot create real network devices on the host and keeps all images in their own home directory. This module shows each limit, why it exists and how to work with it.

## What you will learn

After this module, you can:

- explain why a rootless container cannot publish a port below 1024, and read the setting `net.ipv4.ip_unprivileged_port_start`;
- publish a rootless web server on a port above 1024;
- explain how pasta connects rootless containers to the network;
- find the storage of rootless Podman in `~/.local/share/containers`.

## How the module is laid out

You start with **Low Ports**, which runs into the port limit and works around it, and a graded lab follows right after it. **Network And Storage** then shows pasta, the program that gives rootless containers their network, and the folders where rootless Podman keeps its data.

## Before you start

You should know how `-p <host port>:<container port>` publishes a port and how `curl` fetches a web page. You should know what the module **What Rootless Means** taught: a rootless container has your rights on the host.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/nginx:1.30.8-alpine` is already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
