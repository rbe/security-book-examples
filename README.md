# Code of the book "IT Security in Germany"

Every program, configuration and command that the book prints, sorted by chapter.

This repository is generated, this page included: `make export` in the
[repository of the book](https://github.com/rbe/security-book) writes it from the chapters. A change made
here is lost with the next export, so please report and correct mistakes there. The README of the book says
[how a change gets from a chapter into this repository](https://github.com/rbe/security-book#export-the-programs)
and [how the code is tested](https://github.com/rbe/security-book#run-the-tests). Nothing is tested here.

- A folder with the name of a machine or a system holds the files that belong there, under their real
  paths: `setting-up-pf/fw/etc/pf.conf` is `/etc/pf.conf` on the machine `fw`.
- `commands.md` holds the commands and excerpts of the chapter in the order of the text.
- Words in capitals such as `PRIVATE_KEY_FW` are placeholders.

The files are made for the lab of the book. Some are wrong on purpose, because an exercise looks for the
mistake. Read the chapter before you use one anywhere else.

The code has the [MIT license](LICENSE).

| Chapter | Files |
|---|---|
| [Network and Command Line](network-and-command-line/commands.md) |  |
| [Understanding and Using Cryptography](cryptography/commands.md) |  |
| [Understanding Common Attacks](common-attacks/commands.md) |  |
| [What Is in My Network? Taking Stock with nmap](nmap/commands.md) |  |
| [Wi-Fi and Router in the Office](wifi/commands.md) |  |
| [The Firewall on Every Computer](host-firewalls/commands.md) |  |
| [Workplaces, Phones and Shared Drives](workplaces/commands.md) |  |
| [Email in the Office](office-email/commands.md) |  |
| [Backup in the Small Office](office-backup/commands.md) |  |
| [Which Rules Apply](requirements/commands.md) |  |
| [The Lab](lab/commands.md) |  |
| [Keys and Certificates in Operation](keys-and-certificates/commands.md) | [`ca.cnf`](keys-and-certificates/web/ca.cnf) |
| [Analyzing Network Traffic](traffic-analysis/commands.md) |  |
| [Setting Up pf on OpenBSD](setting-up-pf/commands.md) | [`pf.conf`](setting-up-pf/fw/etc/pf.conf), [`nftables.conf`](setting-up-pf/debian-13/etc/nftables.conf), [`hostname.vio3`](setting-up-pf/fw/etc/hostname.vio3), [`hostname.pppoe0`](setting-up-pf/fw/etc/hostname.pppoe0), [`dhcpd.conf`](setting-up-pf/fw/etc/dhcpd.conf), [`hostname.vlan20`](setting-up-pf/fw/etc/hostname.vlan20) |
| [Running pf](running-pf/commands.md) | [`nftables.guestnet`](running-pf/debian-13/etc/nftables.guestnet), [`pf.conf.three-mistakes`](running-pf/fw/etc/pf.conf.three-mistakes) |
| [Setting Up and Running a VPN](vpn/commands.md) | [`hostname.wg0`](vpn/fw/etc/hostname.wg0), [`office.conf`](vpn/guest/etc/wireguard/office.conf), [`iked.conf`](vpn/fw/etc/iked.conf), [`pf.maintenance`](vpn/fw/etc/pf.maintenance) |
| [Securing Large Networks: The Example of a University](university-network/commands.md) | [`hostname.vlan130`](university-network/fw/etc/hostname.vlan130), [`pf.institute.physics`](university-network/fw/etc/pf.institute.physics), [`hostname.carp130`](university-network/fw/etc/hostname.carp130), [`hostname.pfsync0`](university-network/fw/etc/hostname.pfsync0), [`expired.sh`](university-network/fw/expired.sh) |
| [Hardening Servers](hardening-servers/commands.md) | [`10-hardening.conf`](hardening-servers/debian-13/etc/ssh/sshd_config.d/10-hardening.conf), [`doas.conf`](hardening-servers/openbsd-8-0/etc/doas.conf), [`custom.prf`](hardening-servers/debian-13/etc/lynis/custom.prf), [`nftables.conf`](hardening-servers/debian-13/etc/nftables.conf), [`smb.conf`](hardening-servers/debian-13/etc/samba/smb.conf) |
| [Confining Services and Containers](confining-services/commands.md) | [`fence.conf`](confining-services/web/etc/systemd/system/nginx.service.d/fence.conf), [`juice.container`](confining-services/web/home/.config/containers/systemd/juice.container), [`cluster.fw`](confining-services/proxmox-ve/etc/pve/firewall/cluster.fw) |
| [Scripts of Your Own That Give Nothing Away](own-scripts/commands.md) | [`send-report`](own-scripts/web/usr/local/bin/send-report), [`send-report.service`](own-scripts/web/etc/systemd/system/send-report.service), [`send-report.timer`](own-scripts/web/etc/systemd/system/send-report.timer), [`report.sh`](own-scripts/web/usr/local/bin/report.sh), [`portal.py`](own-scripts/web/portal.py) |
| [Backups That Nobody Can Delete](server-backup/commands.md) | [`backup-reader`](server-backup/web/etc/sudoers.d/backup-reader), [`authorized_keys`](server-backup/web/home/backup-reader/.ssh/authorized_keys), [`config`](server-backup/vault/root/.ssh/config), [`pull-backup`](server-backup/vault/usr/local/bin/pull-backup), [`restic-rest-server`](server-backup/offsite/etc/default/restic-rest-server), [`offsite.env`](server-backup/vault/root/offsite.env), [`copy-backup`](server-backup/vault/usr/local/bin/copy-backup), [`backup`](server-backup/vault/etc/cron.d/backup) |
| [Central Login and Administrator Accounts](central-login/commands.md) | [`krb5.conf`](central-login/office/etc/krb5.conf), [`smb.conf`](central-login/office/etc/samba/smb.conf), [`pam_winbind.conf`](central-login/office/etc/security/pam_winbind.conf), [`20-domain.conf`](central-login/admin/etc/ssh/sshd_config.d/20-domain.conf) |
| [Monitoring and Detecting](monitoring/commands.md) | [`10-receive.conf`](monitoring/loghost/etc/rsyslog.d/10-receive.conf), [`delete-logs`](monitoring/loghost/etc/cron.daily/delete-logs), [`lab.rules`](monitoring/web/etc/suricata/rules/lab.rules), [`05-alarm.conf`](monitoring/loghost/etc/rsyslog.d/05-alarm.conf), [`80-samba.conf`](monitoring/accounts/etc/rsyslog.d/80-samba.conf), [`report`](monitoring/loghost/etc/cron.daily/report) |
| [Vulnerabilities and Advisories](vulnerabilities/commands.md) |  |
| [Rented Servers in the Cloud](rented-servers/commands.md) | [`user-data`](rented-servers/cloud-init/user-data) |
| [Kubernetes: Many Containers, One Cluster](kubernetes/commands.md) | [`config.yaml`](kubernetes/cluster/etc/rancher/k3s/config.yaml), [`services.yaml`](kubernetes/cluster/services.yaml), [`rules.yaml`](kubernetes/cluster/rules.yaml), [`mesh.yaml`](kubernetes/kubernetes/mesh.yaml), [`too-much.yaml`](kubernetes/cluster/too-much.yaml), [`pdf-strict.yaml`](kubernetes/cluster/pdf-strict.yaml) |
| [Web Applications and OWASP](owasp/commands.md) | [`voucher.py`](owasp/admin/voucher.py) |
| [Untrusted Input and Cookies](untrusted-input/commands.md) | [`testpage.py`](untrusted-input/admin/testpage.py), [`stranger.html`](untrusted-input/office/stranger.html) |
| [The Assistant That Acts by Itself](ai-agents/commands.md) | [`assistant.py`](ai-agents/web/opt/assistant/assistant.py), [`receiver.py`](ai-agents/web/opt/assistant/receiver.py), [`meeting.txt`](ai-agents/web/opt/assistant/meeting.txt), [`photo.txt`](ai-agents/web/opt/assistant/photo.txt) |
| [The Web Proxy as a Doorkeeper](web-proxy/commands.md) | [`headers.conf`](web-proxy/proxy/etc/nginx/lab/headers.conf), [`answers.conf`](web-proxy/proxy/etc/nginx/lab/answers.conf), [`shop.conf`](web-proxy/proxy/etc/nginx/conf.d/shop.conf), [`dex.yaml`](web-proxy/proxy/dex.yaml), [`oauth2-proxy.cfg`](web-proxy/proxy/oauth2-proxy.cfg), [`search.conf`](web-proxy/proxy/exceptions/search.conf), [`intake.py`](web-proxy/proxy/usr/local/bin/intake.py), [`intake.service`](web-proxy/proxy/etc/systemd/system/intake.service), [`squid.conf`](web-proxy/proxy/etc/squid/squid.conf) |
| [A Shop That Does Not Know Its Customers](online-shop/commands.md) | [`registry.py`](online-shop/web/home/registry/registry.py) |
| [Simulating Attacks in the Lab](simulating-attacks/commands.md) |  |
| [Responding and Improving](responding/commands.md) | [`pf.emergency`](responding/fw/etc/pf.emergency), [`nftables.emergency`](responding/debian-13/etc/nftables.emergency) |
