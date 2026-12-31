# Understanding and Using Cryptography

## Hash function: the fingerprint

Debian 13:

```console
$ echo 'Invoice: 100 Euro' | sha256sum
b9f212ed0bae6de44b880daa9f90f8b7afea8349070802afcccd628996695db0  -
$ echo 'Invoice: 900 Euro' | sha256sum
6e60a454d0a6130db598f76af862dd4b52cfaa39d3a71092abcfeb1a21dad320  -
```

## Digital signature: origin and integrity

Debian 13, signify-openbsd:

```console
$ signify-openbsd -G -p jonas.pub -s jonas.sec
$ signify-openbsd -S -s jonas.sec -m invoice.txt
$ signify-openbsd -V -p jonas.pub -m invoice.txt
Signature Verified
```

Debian 13, signify-openbsd:

```console
$ signify-openbsd -V -p jonas.pub -m invoice.txt
signify-openbsd: signature verification failed
```

## Looking at a certificate

Debian 13, OpenSSL:

```console
$ openssl s_client -connect www.openbsd.org:443 -servername www.openbsd.org </dev/null 2>/dev/null \
    | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

Debian 13, OpenSSL:

```console
subject=CN=nas.office.example
issuer=CN=nas.office.example
notBefore=Dec 25 11:02:35 2026 GMT
notAfter=Dec 25 11:02:35 2027 GMT
X509v3 Subject Alternative Name:
    DNS:nas.office.example, IP Address:192.168.10.11
```

## Creating a key pair

Debian 13, GnuPG:

```console
$ gpg --quick-generate-key "Jonas <jonas@office.example>" default default 2y
$ gpg --list-keys
pub   ed25519 2026-12-22 [SC] [expires: 2028-12-21]
      D7CB35833AAE5932BBB06F9009462D9E50DD28E3
uid           [ultimate] Jonas <jonas@office.example>
sub   cv25519 2026-12-22 [E]
```

## The hard part: whose key is this?

Debian 13, GnuPG:

```console
$ gpg --import jonas.asc
$ gpg --verify invoice.txt.asc invoice.txt
gpg: Good signature from "Jonas <jonas@office.example>" [unknown]
gpg: WARNING: This key is not certified with a trusted signature!
gpg:          There is no indication that the signature belongs to the owner.
```

Debian 13, GnuPG:

```console
$ gpg --quick-lsign-key D7CB35833AAE5932BBB06F9009462D9E50DD28E3
$ gpg --verify invoice.txt.asc invoice.txt
gpg: Good signature from "Jonas <jonas@office.example>" [full]
```

## Encrypting and decrypting

Debian 13, GnuPG:

```console
$ gpg --armor --encrypt --sign -r anna@office.example invoice.txt
$ gpg --decrypt invoice.txt.asc
```

## Exercise: Real or not?

Debian 13, GnuPG:

```console
$ mkdir -m 700 gpg-jonas gpg-anna
$ gpg --homedir gpg-jonas --quick-generate-key "Jonas <jonas@office.example>" default default 1m
$ gpg --homedir gpg-anna --quick-generate-key "Anna <anna@office.example>" default default 1m
$ gpg --homedir gpg-jonas --armor --export > jonas.asc
$ gpg --homedir gpg-jonas --armor --detach-sign invoice.txt
$ gpg --homedir gpg-anna --import jonas.asc
```
