# Rented Servers in the Cloud

## Born hardened: cloud-init

cloud-init: [`user-data`](cloud-init/user-data)

cloud-init:

```console
$ cloud-init schema --config-file user-data
Valid schema user-data
```

## Exercise: A server that sets itself up

Proxmox VE:

```console
# qm clone 900 240 --name rental --full
# qm start 240
```

rental, Debian 13:

```console
rental# apt update && apt install cloud-init
rental# mkdir -p /var/lib/cloud/seed/nocloud
rental# printf 'instance-id: rental-1\nlocal-hostname: rental\n' \
    > /var/lib/cloud/seed/nocloud/meta-data
```

rental, Debian 13:

```console
rental# cloud-init schema --config-file /var/lib/cloud/seed/nocloud/user-data
rental# reboot
```

rental, Debian 13:

```console
rental# ip address add 169.254.169.254/32 dev lo
rental# mkdir /tmp/meta && echo secret > /tmp/meta/user-data
rental# python3 -m http.server 80 --bind 169.254.169.254 --directory /tmp/meta &
rental# curl -s -m 3 http://169.254.169.254/user-data
rental# su nobody -s /bin/sh -c 'curl -s -m 3 http://169.254.169.254/user-data; echo $?'
```
