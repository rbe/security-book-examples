# Monitoring and Detecting

## Where the logs are

Debian 13, OpenBSD 8.0:

```console
# journalctl -u ssh --since "1 hour ago"
# journalctl -p err -b
# grep 'Failed password' /var/log/authlog
```

Windows 11:

```console
PS> Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4625; StartTime=(Get-Date).AddHours(-1)}
```

macOS 26:

```console
$ log show --last 1h --info --predicate 'process == "sshd-session"'
```

## A simple collection point in the lab

Proxmox VE:

```console
# ifreload -a
# qm shutdown 201
# qm set 201 --net3 virtio,bridge=vmbr50
# qm start 201
```

fw, OpenBSD 8.0:

```console
# echo 'inet 10.10.50.1 255.255.255.0' > /etc/hostname.vio3
# sh /etc/netstart vio3
```

fw, OpenBSD 8.0, pf:

```text
logzone = "vio3"
loghost = "10.10.50.20"

antispoof log quick for { $lan $guest $dmz $logzone }

# --- To the log zone ---
pass in on { $lan $dmz } inet proto tcp to $loghost port 514        # (9)
pass in on $lan inet proto tcp from $admin to $loghost port 22      # (14)
```

loghost, Debian 13, rsyslog: [`/etc/rsyslog.d/10-receive.conf`](loghost/etc/rsyslog.d/10-receive.conf)

loghost, Debian 13:

```console
# find /var/log/remote -mindepth 1 -maxdepth 1 -type d ! -newermt "$(date +%F)"
```

## How long to keep it on the collection point

loghost, Debian 13: [`/etc/cron.daily/delete-logs`](loghost/etc/cron.daily/delete-logs)

loghost, Debian 13:

```console
# touch -d '92 days ago' /var/log/remote/10.10.30.10/old.log
# touch -d yesterday /var/log/remote/10.10.30.10/new.log
# /etc/cron.daily/delete-logs
# ls /var/log/remote/10.10.30.10/
```

## A rule of your own

web, Debian 13, Suricata: [`/etc/suricata/rules/lab.rules`](web/etc/suricata/rules/lab.rules)

web, Debian 13, Suricata:

```console
# suricata -T -c /etc/suricata/suricata.yaml -S /etc/suricata/rules/lab.rules
# suricata -c /etc/suricata/suricata.yaml -S /etc/suricata/rules/lab.rules -i ens18
```

## Triggering it

fw, OpenBSD 8.0, pf:

```console
fw# (cat /etc/pf.conf; echo 'pass in on vio0 inet from 10.10.10.10 to 10.10.30.10') | pfctl -f -
```

web, Debian 13, Suricata:

```text
12/22/2026-15:25:03.356368  [**] [1:1000001:1] LAB port scan suspected [**] [Classification: Attempted Information Leak] [Priority: 2] {TCP} 10.10.10.10:64978 -> 10.10.30.10:113
```

admin, Debian 13:

```console
# nmap -sS -p 1-30 --max-rate 1 10.10.30.10
```

## Decoys: an alarm without false alarms

loghost, Debian 13, rsyslog:

```text
if ($msg contains "svc-archive") then {
    action(type="omfile" file="/var/log/alarm.log")
}
```

web, Debian 13:

```text
sshd-session[2044]: Invalid user svc-archive from 10.10.10.30 port 35266
```

## The whole way in one example

fw, OpenBSD 8.0, pf:

```text
* * * * * -s /usr/sbin/tcpdump -n -e -l -i pflog0 2>/dev/null | /usr/bin/logger -t pf -p local0.info
```

loghost, Debian 13, rsyslog: [`/etc/rsyslog.d/05-alarm.conf`](loghost/etc/rsyslog.d/05-alarm.conf)

web, Debian 13:

```console
$ nc -z -w 1 10.10.10.10 22
```

loghost, Debian 13:

```console
# cat /home/jonas/Maildir/new/*
...
Subject: ALARM: DMZ wants into the LAN
...
2026-12-27T14:24:04+00:00 10.10.50.1 pf: 14:24:03.822235 rule 0/(match) block in
on vio2: 10.10.30.10.52566 > 10.10.10.10.22: S 3309840430:3309840430(0) win 64240 ...
```

loghost, Debian 13, OpenSMTPD:

```text
table access file:/etc/smtpd-access
action "relay" relay host smtp+tls://office@mail.provider.example:587 auth <access>
```

## Two more alarms: backup and administrators

accounts, Debian 13, rsyslog: [`/etc/rsyslog.d/80-samba.conf`](accounts/etc/rsyslog.d/80-samba.conf)

## The daily proof that the way still works

loghost, Debian 13: [`/etc/cron.daily/report`](loghost/etc/cron.daily/report)

## Exercise: An alarm that hits

web, Debian 13, Suricata:

```text
alert tcp 10.10.30.10 any -> 10.10.10.0/24 any (msg:"LAB DMZ wants into the LAN"; flags:S,12; classtype:policy-violation; sid:1000003; rev:1;)
```
