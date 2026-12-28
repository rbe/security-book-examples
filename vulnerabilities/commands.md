# Vulnerabilities and Advisories

## Reading OpenBSD errata

fw, OpenBSD 8.0:

```console
# syspatch -c
# syspatch
```

## The trap with the version number

Debian 13:

```console
$ dpkg-query -W openssh-server
openssh-server  1:9.2p1-2+deb12u7
```

## A small tool for Debian

Debian 13:

```console
# apt install debsecan
# debsecan --suite trixie --only-fixed
```
