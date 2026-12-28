# Confining Services and Containers

## Programs that confine themselves

fw, OpenBSD 8.0:

```console
# ps -ax -o stat,command
```

## The fence

web, Debian 13, nginx: [`/etc/systemd/system/nginx.service.d/fence.conf`](web/etc/systemd/system/nginx.service.d/fence.conf)

web, Debian 13, nginx:

```console
# systemctl daemon-reload
# systemctl restart nginx
$ curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1/
```

## Too tight, and what then

web, Debian 13, nginx:

```text
open() "/var/log/nginx/error.log" failed (13: Permission denied)
```

## What the score says

web, Debian 13, nginx:

```console
$ systemd-analyze security nginx
```

## Tightening containers

web, Debian 13, Podman:

```console
$ podman run --rm --read-only --tmpfs /tmp --cap-drop=all \
    --security-opt no-new-privileges --user 1000:1000 \
    --memory 128m --pids-limit 50 docker.io/library/alpine:3.23 id -u
```

## As a service, with all switches in one file

web, Debian 13, Podman: [`~/.config/containers/systemd/juice.container`](web/home/.config/containers/systemd/juice.container)

web, Debian 13, Podman:

```console
$ systemctl --user daemon-reload
$ systemctl --user start juice
# loginctl enable-linger jonas
```

## The host below it all

Proxmox VE, firewall: [`/etc/pve/firewall/cluster.fw`](proxmox-ve/etc/pve/firewall/cluster.fw)

## Exercise: Confining a web server and a container

web, Debian 13:

```console
# systemd-run --quiet --pipe --wait -p ProtectSystem=strict \
    -p ReadWritePaths=/var/log/nginx \
    sh -c 'touch /etc/probe; touch /var/log/nginx/probe && echo works'
```
