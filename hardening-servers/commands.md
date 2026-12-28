# Hardening Servers

## Step 2: Leave things out

Debian 13:

```console
# ss -tulpn
# systemctl list-unit-files --type=service --state=enabled
# apt purge PACKAGE
# apt autoremove --purge
```

## Step 3: Access

Debian 13:

```console
# usermod --lock --expiredate 1 NAME
```

Debian 13, SSH: [`/etc/ssh/sshd_config.d/10-hardening.conf`](debian-13/etc/ssh/sshd_config.d/10-hardening.conf)

Debian 13:

```console
# groupadd ssh-users
# usermod -aG ssh-users jonas
# sshd -t && systemctl reload ssh
```

## Step 4: Permissions

OpenBSD 8.0: [`/etc/doas.conf`](openbsd-8-0/etc/doas.conf)

Debian 13:

```console
# find / -xdev -type f -perm -0002 2>/dev/null
```

## Measuring with Lynis

Debian 13:

```console
# apt install lynis
# lynis audit system --quick
```

Debian 13:

```text
  Warnings (3):
  Suggestions (54):
  Hardening index : 58 [###########         ]
  Tests performed : 245
```

Debian 13: [`/etc/lynis/custom.prf`](debian-13/etc/lynis/custom.prf)

## The way with zones: firewalld

Fedora, Red Hat, firewalld:

```console
# firewall-cmd --permanent --new-zone=management
# firewall-cmd --permanent --zone=management --add-source=10.10.10.0/24
# firewall-cmd --permanent --zone=management --add-service=ssh
# firewall-cmd --permanent --zone=public --remove-service=ssh
# firewall-cmd --reload
# firewall-cmd --list-all-zones
```

## The direct way: nft

Debian 13, nftables: [`/etc/nftables.conf`](debian-13/etc/nftables.conf)

Debian 13, nftables:

```console
# nft -c -f /etc/nftables.conf
# (sleep 120; nft flush ruleset) &
# nft -f /etc/nftables.conf
# systemctl enable nftables
```

## Creating folders and groups

Debian 13, Samba:

```console
# apt install samba smbclient
# groupadd office
# groupadd p-north
# groupadd p-south
# usermod -aG office,p-north jonas
# useradd --create-home --shell /usr/sbin/nologin --groups office,p-south mira
# install -d -m 0750 -o root -g office /srv/projects
# install -d -m 2775 -o root -g p-north /srv/projects/north
# install -d -m 2775 -o root -g p-south /srv/projects/south
```

## The share

Debian 13, Samba: [`/etc/samba/smb.conf`](debian-13/etc/samba/smb.conf)

Debian 13, Samba:

```console
# smbpasswd -a jonas
# smbpasswd -a mira
# testparm -s
# systemctl restart smbd
```

## The proof

Debian 13, Samba:

```console
$ smbclient //127.0.0.1/projects -U mira
smb: \> cd north
smb: \north\> get plan.txt
getting file \north\plan.txt of size 5 as plan.txt
smb: \north\> put plan.txt
NT_STATUS_ACCESS_DENIED opening remote file \north\plan.txt
smb: \north\> rename plan.txt plan.txt.locked
NT_STATUS_ACCESS_DENIED renaming files \north\plan.txt -> \north\plan.txt.locked
smb: \north\> del plan.txt
NT_STATUS_ACCESS_DENIED deleting remote file \north\plan.txt
```

## Closing projects

Debian 13:

```console
# chown -R root:p-north /srv/projects/north
# chmod -R g-w /srv/projects/north
```

## Changing with a way back

Debian 13:

```console
# cp -p /etc/ssh/sshd_config /root/sshd_config.old
# systemd-run --on-active=10min --unit=way-back \
    sh -c 'cp -p /root/sshd_config.old /etc/ssh/sshd_config; systemctl restart ssh'
```

Debian 13:

```console
# systemctl stop way-back.timer
```

## Exercise: Before and after

Debian 13:

```console
# lynis audit system --quick --no-colors > lynis-before.txt
# ss -tuln | tail -n +2 | wc -l
# systemctl list-unit-files --type=service --state=enabled | grep -c enabled
# grep -vE '(nologin|false)$' /etc/passwd
```
