# Email in the Office

## Checking the sender: SPF, DKIM and DMARC

DNS:

```text
office.example.                     TXT "v=spf1 include:_spf.hoster.example -all"
s2026._domainkey.office.example.    TXT "v=DKIM1; k=rsa; p=MIIBIjANBgkq..."
_dmarc.office.example.              TXT "v=DMARC1; p=none; rua=mailto:dmarc@office.example"
```

Linux, macOS:

```console
$ dig +short TXT office.example
$ dig +short TXT _dmarc.office.example
```

Windows 11:

```console
PS> Resolve-DnsName -Type TXT _dmarc.office.example
```
