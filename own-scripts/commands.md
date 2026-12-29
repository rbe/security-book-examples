# Scripts of Your Own That Give Nothing Away

## Where does the password go?

web, Debian 13:

```console
$ ps -eo user,args | grep passwor[t]
root     /bin/sh /usr/local/bin/report.sh --password=secret
```

## Errors that simply carry on

web, Debian 13, Bash:

```bash
#!/bin/bash
set -euo pipefail
```

web, Debian 13:

```console
$ flock --nonblock ~/report.lock echo "second run"; echo $?
1
```

## Code from others

web, Debian 13:

```console
$ sha256sum -c helper-tool.sha256
helper-tool-2.4.1.tar.gz: OK
```

## A script with a fence

web, Debian 13, Bash: [`/usr/local/bin/send-report`](web/usr/local/bin/send-report)

web, Debian 13, systemd: [`/etc/systemd/system/send-report.service`](web/etc/systemd/system/send-report.service)

web, Debian 13, systemd: [`/etc/systemd/system/send-report.timer`](web/etc/systemd/system/send-report.timer)

## Exercise: The inherited script

web, Debian 13, sh: [`/usr/local/bin/report.sh`](web/usr/local/bin/report.sh)

web, Debian 13:

```console
# apt install shellcheck curl
# shellcheck /usr/local/bin/report.sh
```

web, Debian 13, Python: [`portal.py`](web/portal.py)

web, Debian 13:

```console
# install -m 600 /dev/null /etc/send-report.token
# echo lab-token > /etc/send-report.token
# chmod 755 /usr/local/bin/send-report
# systemctl daemon-reload
# systemctl start send-report.service
# systemctl enable --now send-report.timer
```
