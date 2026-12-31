# Backup in the Small Office

## An account that can only read

office server, Debian 13, Samba:

```text
[backup]
    path = /srv
    valid users = backup-reader
    hosts allow = 192.168.10.11
    read only = yes
    force user = root
    browseable = no
```

office server, Debian 13, Samba:

```console
# useradd --system --shell /usr/sbin/nologin backup-reader
# smbpasswd -a backup-reader
# testparm -s
# systemctl restart smbd
```

## Setting it up once

Debian 13, restic:

```console
# export RESTIC_REPOSITORY=/media/disk-a/backup
# restic init
enter password for new repository:
enter password again:
created restic repository 6abb2a5f39 at /media/disk-a/backup

Please note that knowledge of your password is required to access
the repository. Losing your password means that your data is
irrecoverably lost.
```

Windows 11, restic:

```console
PS> $env:RESTIC_REPOSITORY = 'E:\backup'
```

## Every Friday

Debian 13, restic:

```console
# restic backup /srv
using parent snapshot 120bce4d

Files:           0 new,     0 changed,     6 unmodified
...
snapshot a902e6f7 saved
# restic check --read-data-subset=5%
...
no errors were found
# restic forget --keep-within 90d --keep-within-monthly 1y --prune
```

## If the NAS is the file server

Windows 11, restic:

```console
PS> $env:RESTIC_REPOSITORY = 'E:\backup'
PS> net use \\nas\office /user:backup-reader *
PS> restic backup \\nas\office
PS> restic check --read-data-subset=5%
PS> restic forget --keep-within 90d --keep-within-monthly 1y --prune
PS> net use \\nas\office /delete
```

## Getting it back

Debian 13, restic:

```console
# restic snapshots --compact
ID        Time                 Host    Tags    Size
----------------------------------------------------------
120bce4d  2026-12-11 15:02:33  server          976.569 KiB
a902e6f7  2026-12-18 15:04:34  server          976.569 KiB
2249a03e  2026-12-25 15:01:35  server          781.257 KiB
----------------------------------------------------------
```

Debian 13, restic:

```console
# restic diff a902e6f7 2249a03e
M    /srv/projects/north/plan1.txt
M    /srv/projects/north/plan2.txt
M    /srv/projects/north/plan3.txt
-    /srv/projects/north/plan5.txt
...
# restic find plan5.txt
Found matching entries in snapshot a902e6f7 from 2026-12-18 15:04:34
/srv/projects/north/plan5.txt
```

Debian 13, restic:

```console
# restic restore a902e6f7 --target /srv/restored --include /srv/projects/north
Summary: Restored 8 / 6 files/dirs (976.562 KiB / 976.562 KiB) in 0:00
```
