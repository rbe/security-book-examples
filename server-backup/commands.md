# Backups That Nobody Can Delete

## Fetch instead of deliver

fw, OpenBSD 8.0, pf:

```text
vault = "10.10.10.40"

pass in on $lan inet proto tcp from { $admin $vault } to $web port 22     # (3)
```

## Creating the two computers

Proxmox VE:

```console
# qm clone 900 213 --name vault --full
# qm clone 900 214 --name offsite --full
# qm start 214
```

offsite, Debian 13:

```console
offsite# apt update && apt install restic-rest-server sudo
offsite# poweroff
```

Proxmox VE:

```console
# qm set 213 --net0 virtio,bridge=vmbr10
# qm set 214 --net0 virtio,bridge=vmbr10
```

## On `web`: an account that can only read

vault, Debian 13:

```console
vault# ssh-keygen -t ed25519 -f /root/.ssh/id_backup -N "" -C vault
```

web, Debian 13:

```console
web# useradd --create-home --shell /bin/sh backup-reader
web# usermod -aG ssh-users backup-reader
web# visudo -f /etc/sudoers.d/backup-reader
```

web, Debian 13: [`/etc/sudoers.d/backup-reader`](web/etc/sudoers.d/backup-reader)

web, Debian 13: [`/home/backup-reader/.ssh/authorized_keys`](web/home/backup-reader/.ssh/authorized_keys)

web, Debian 13:

```console
web# chown -R backup-reader:backup-reader /home/backup-reader/.ssh
web# chmod 700 /home/backup-reader/.ssh
web# chmod 600 /home/backup-reader/.ssh/authorized_keys
```

## On `vault`: the counter-check first

vault, Debian 13: [`/root/.ssh/config`](vault/root/.ssh/config)

vault, Debian 13:

```console
vault# rsync web:/projects/north/
drwxrwsr-x          4,096 2026/12/24 09:04:04 .
-rw-r--r--        200,000 2026/12/24 09:04:04 plan1.txt
...
vault# rsync /etc/hostname web:/projects/
/usr/bin/rrsync error: sending to read-only server is not allowed
vault# ssh -T web
/usr/bin/rrsync error: Not invoked via sshd
```

## Keeping versions with restic

vault, Debian 13, restic:

```console
vault# mkdir -m 700 /srv/image
vault# (umask 077; openssl rand -base64 24 > /root/restic-password)
vault# export RESTIC_REPOSITORY=/srv/restic RESTIC_PASSWORD_FILE=/root/restic-password
vault# restic init
created restic repository 4c93c2addd at /srv/restic
```

## The script

vault, Debian 13, restic: [`/usr/local/bin/pull-backup`](vault/usr/local/bin/pull-backup)

vault, Debian 13:

```console
vault# pull-backup web
<13>Dec 24 09:04:08 backup: OK web 5 new, 0 changed, 0 unmodified
vault# pull-backup nohost
ssh: Could not resolve hostname nohost: Name or service not known
...
<13>Dec 24 09:02:00 backup: FAILED nohost
```

vault, Debian 13:

```text
0 2 * * * root /usr/local/bin/pull-backup web
```

## The second copy: append only

offsite, Debian 13, restic:

```console
offsite# install -d -m 700 -o restic-rest-server -g restic-rest-server /srv/offsite
offsite# cd /etc/restic-rest-server
offsite# openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
    -days 730 -subj "/CN=offsite" -addext "subjectAltName=IP:10.10.10.41" \
    -keyout offsite.key -out offsite.crt
offsite# chgrp restic-rest-server offsite.key && chmod 640 offsite.key
offsite# htpasswd -nB vault > users.htpasswd
```

offsite, Debian 13, restic: [`/etc/default/restic-rest-server`](offsite/etc/default/restic-rest-server)

offsite, Debian 13, restic:

```console
offsite# systemctl enable restic-rest-server
offsite# systemctl restart restic-rest-server
offsite# ss -tln | grep 8000
LISTEN 0      4096     10.10.10.41:8000       0.0.0.0:*
```

vault, Debian 13, restic: [`/root/offsite.env`](vault/root/offsite.env)

vault, Debian 13, restic:

```console
vault# . /root/offsite.env
vault# restic init --from-repo /srv/restic \
    --from-password-file /root/restic-password --copy-chunker-params
```

vault, Debian 13, restic: [`/usr/local/bin/copy-backup`](vault/usr/local/bin/copy-backup)

vault, Debian 13: [`/etc/cron.d/backup`](vault/etc/cron.d/backup)

## The proof: deleting as an intruder

vault, Debian 13, restic:

```console
vault# . /root/offsite.env
vault# restic forget --keep-last 1 --prune
...
Fatal: unexpected HTTP response (403): 403 Forbidden
vault# restic snapshots --compact
...
5 snapshots
```

## And who cleans up there?

offsite, Debian 13, restic:

```console
offsite# sudo -u restic-rest-server restic -r /srv/offsite/vault --no-cache \
    --password-file /etc/restic-rest-server/password forget --keep-within 90d --prune
```

## Back onto the server

vault, Debian 13, restic:

```console
vault# export RESTIC_REPOSITORY=/srv/restic RESTIC_PASSWORD_FILE=/root/restic-password
vault# restic snapshots --compact
ID        Time                 Host    Tags    Size
----------------------------------------------------------
df6474d4  2026-12-24 09:04:05  vault  web     976.562 KiB
91a31b8c  2026-12-24 09:04:10  vault  web     976.562 KiB
45872658  2026-12-24 09:04:14  vault  web     781.250 KiB
```

vault, Debian 13, restic:

```console
vault# restic diff 91a31b8c 45872658
M    /srv/image/web/projects/north/plan1.txt
M    /srv/image/web/projects/north/plan2.txt
M    /srv/image/web/projects/north/plan3.txt
-    /srv/image/web/projects/north/plan5.txt
...
vault# restic find plan5.txt
Found matching entries in snapshot 91a31b8c from 2026-12-24 09:04:10
/srv/image/web/projects/north/plan5.txt
...
```

vault, Debian 13, restic:

```console
vault# restic dump 91a31b8c:/srv/image/web/projects / > /root/projects.tar
```

web, Debian 13:

```console
web# tar --numeric-owner -xpf projects.tar -C /srv/projects north
```

## Databases and whole machines

Proxmox VE:

```console
# pvesm add dir backup-disk --path /mnt/backup --content backup \
    --prune-backups keep-daily=7,keep-weekly=4
# vzdump 231 --storage backup-disk --mode snapshot --compress zstd
# pvesm list backup-disk
```

Proxmox VE:

```console
# qmrestore backup-disk:backup/vzdump-qemu-231-2026_12_24-02_30_00.vma.zst 931 --unique 1
# qm set 931 --name trial --net0 virtio,bridge=vmbr30,link_down=1
# qm start 931
```

Proxmox VE:

```console
# pvesh create /cluster/backup --id nightly --schedule '02:30' --storage backup-disk \
    --mode snapshot --compress zstd --vmid 201,231
```

## Exercise: The damage and the way back

web, Debian 13:

```console
web# groupadd -f p-north
web# install -d -m 2775 -g p-north /srv/projects/north
web# cd /srv/projects/north
web# for i in 1 2 3 4 5; do head -c 200000 /dev/urandom > plan$i.txt; done
web# sha256sum * > /root/sums.txt
```

web, Debian 13:

```console
web# for i in 1 2 3; do head -c 200000 /dev/urandom > plan$i.txt; done; rm plan5.txt
```
