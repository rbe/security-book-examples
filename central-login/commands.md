# Central Login and Administrator Accounts

## The domain controller

Proxmox VE:

```console
# qm clone 900 215 --name accounts --full
# qm start 215
```

accounts, Debian 13:

```console
accounts# apt update
accounts# install -d /var/tmp/member
accounts# apt install --download-only -o Dir::Cache::archives=/var/tmp/member \
    winbind libpam-winbind libnss-winbind krb5-user smbclient
accounts# apt install samba-ad-dc winbind krb5-user smbclient bind9-dnsutils
accounts# poweroff
```

accounts, Debian 13:

```text
10.10.10.5  accounts.ad.lab.example  accounts
```

accounts, Debian 13, Samba:

```console
accounts# systemctl disable --now smbd nmbd winbind
accounts# rm /etc/samba/smb.conf
accounts# samba-tool domain provision --realm=AD.LAB.EXAMPLE --domain=LAB \
    --server-role=dc --dns-backend=SAMBA_INTERNAL
accounts# cp /var/lib/samba/private/krb5.conf /etc/krb5.conf
accounts# systemctl unmask samba-ad-dc
accounts# systemctl enable --now samba-ad-dc
```

accounts, Debian 13, Samba:

```console
accounts# cat /etc/resolv.conf
search ad.lab.example
nameserver 10.10.10.5
accounts# host -t SRV _ldap._tcp.ad.lab.example
_ldap._tcp.ad.lab.example has SRV record 0 100 389 accounts.ad.lab.example.
```

## Password rules

accounts, Debian 13, Samba:

```console
accounts# samba-tool domain passwordsettings show
Password complexity: on
Minimum password length: 7
Maximum password age (days): 42
Account lockout threshold (attempts): 0
...
```

accounts, Debian 13, Samba:

```console
accounts# samba-tool domain passwordsettings set --min-pwd-length=12 --max-pwd-age=0 \
    --complexity=off --account-lockout-threshold=10 --account-lockout-duration=15 \
    --reset-account-lockout-after=15
```

## Accounts and groups

accounts, Debian 13, Samba:

```console
accounts# samba-tool user create mira
accounts# samba-tool user create jonas-adm --description="Manages servers"
accounts# samba-tool group add office
accounts# samba-tool group add server-admins
accounts# samba-tool group addmembers office mira
accounts# samba-tool group addmembers server-admins jonas-adm
```

accounts, Debian 13, Samba:

```console
accounts# samba-tool group addmembers "Protected Users" jonas-adm
```

accounts, Debian 13, Samba:

```console
accounts# smbclient //accounts.ad.lab.example/netlogon -U jonas-adm --use-kerberos=off -c ls
session setup failed: NT_STATUS_ACCOUNT_RESTRICTION
accounts# smbclient //accounts.ad.lab.example/netlogon -U jonas-adm --use-kerberos=required -c ls
  .                                   D        0  Thu Dec 24 09:12:07 2026
...
```

## An account only for joining

accounts, Debian 13, Samba:

```console
accounts# samba-tool user create joiner
accounts# wbinfo -n joiner
S-1-5-21-222636298-189783016-1751437086-1110 SID_USER (1)
accounts# samba-tool dsacl set \
    --objectdn="CN=Computers,DC=ad,DC=lab,DC=example" \
    --sddl="(OA;;CC;bf967a86-0de6-11d0-a285-00aa003049e2;;S-1-5-21-...-1110)"
```

## On `office` and `admin`

office, Debian 13, Samba:

```console
office# apt install /var/tmp/member/*.deb
```

office, Debian 13, Samba: [`/etc/krb5.conf`](office/etc/krb5.conf)

office, Debian 13, Samba: [`/etc/samba/smb.conf`](office/etc/samba/smb.conf)

office, Debian 13, Samba:

```console
office# net ads join -U joiner
Using short domain name -- LAB
Joined 'OFFICE' to dns domain 'ad.lab.example'
office# systemctl enable winbind
office# systemctl restart winbind
office# pam-auth-update --enable winbind mkhomedir
```

office, Debian 13, Samba:

```console
office# wbinfo -t
checking the trust secret for domain LAB via RPC calls succeeded
office# id mira
uid=11103(mira) gid=10513(domain users) groups=10513(domain users),11103(mira),11106(office)
```

## Who may go where?

office, Debian 13, Samba: [`/etc/security/pam_winbind.conf`](office/etc/security/pam_winbind.conf)

admin, Debian 13:

```console
admin# visudo -f /etc/sudoers.d/server-admins
admin# cat /etc/sudoers.d/server-admins
%server-admins ALL=(ALL:ALL) ALL
```

## The back door: SSH keys

accounts/office, Debian 13:

```console
accounts# samba-tool user disable mira
$ ssh mira@10.10.10.30
mira@office:~$
```

admin, Debian 13: [`/etc/ssh/sshd_config.d/20-domain.conf`](admin/etc/ssh/sshd_config.d/20-domain.conf)

## When the login itself fails

accounts, Debian 13, Samba:

```console
accounts# install -d -m 700 /srv/domain
accounts# samba-tool domain backup offline --targetdir=/srv/domain
...
Backup succeeded.
```

## When the domain itself was taken over

accounts, Debian 13, Samba:

```console
accounts# samba-tool user setpassword krbtgt --random-password
accounts# samba-tool user show krbtgt --attributes=msDS-KeyVersionNumber
...
msDS-KeyVersionNumber: 2
```

accounts2, Debian 13, Samba:

```console
# samba-tool domain backup restore --backup-file=/root/samba-backup-DATE.tar.bz2 \
    --targetdir=/var/lib/samba-new --newservername=accounts2 --host-ip=10.10.10.5
# cp /var/lib/samba-new/etc/smb.conf /etc/samba/smb.conf
# cp /var/lib/samba-new/private/krb5.conf /etc/krb5.conf
# systemctl unmask samba-ad-dc
# systemctl enable --now samba-ad-dc
```

## The two messages that matter

accounts, Debian 13, Samba:

```text
    log level = 1 auth_audit:3 dsdb_group_audit:5
```

accounts, Debian 13, Samba:

```text
Auth: [Kerberos KDC,ENC-TS Pre-authentication] user [Administrator@AD.LAB.EXAMPLE]
  status [NT_STATUS_WRONG_PASSWORD] remote host [ipv4:10.10.10.5:54564]
Group Change [Added] at [Thu, 24 Dec 2026 09:21:35.735708 UTC] status [Success]
  Remote host [ipv4:10.10.10.10:37620] Group [CN=Domain Admins,...] User [CN=Mira,...]
```

## The same with Windows, Entra and Proxmox

Proxmox VE:

```console
# pveum group add admins --comment "Server administration"
# pveum acl modify / --groups admins --roles Administrator
# pveum user add jonas@pve --groups admins
# pveum passwd jonas@pve
```

## LAPS: no administrator password twice

Windows Server 2025:

```console
PS> Update-LapsADSchema
PS> Set-LapsADComputerSelfPermission -Identity Workplaces
PS> Set-LapsADReadPasswordPermission -Identity Workplaces `
      -AllowedPrincipals 'OFFICE\Workplace-Admins'
```

## Exercise: One account, three computers

admin, Debian 13, Samba:

```console
admin# samba-tool group addmembers "Domain Admins" mira \
    -H ldap://accounts.ad.lab.example -U Administrator
```
