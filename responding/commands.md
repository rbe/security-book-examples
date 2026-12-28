# Responding and Improving

## Step 2: Contain

fw, OpenBSD 8.0, pf:

```console
# pfctl -t blocked -T add 10.10.30.10
# pfctl -k 10.10.30.10
# pfctl -k 0.0.0.0/0 -k 10.10.30.10
```

Debian 13, nftables:

```console
# nft add element inet fw blocked { 10.10.30.10 }
# nft insert rule inet fw forward ip daddr 10.10.30.10 drop
# conntrack -D -s 10.10.30.10
# conntrack -D -d 10.10.30.10
```

## Step 3: Preserve evidence

Proxmox VE:

```console
# qm snapshot 231 incident --vmstate 1
```

fw, OpenBSD 8.0, pf:

```console
# pfctl -ss > states.txt
# cp /var/log/pflog* /var/incident/
```

admin, Debian 13:

```console
$ sha256sum * > checksums.txt
```

## What is added to the card

fw, OpenBSD 8.0, pf: [`/etc/pf.emergency`](fw/etc/pf.emergency)

fw, OpenBSD 8.0, pf:

```console
# pfctl -nf /etc/pf.emergency && pfctl -f /etc/pf.emergency
# pfctl -k 10.10.20.0/24
# pfctl -k 0.0.0.0/0 -k 10.10.20.0/24
# pfctl -k 10.10.30.0/24
# pfctl -k 0.0.0.0/0 -k 10.10.30.0/24
```

Debian 13, nftables: [`/etc/nftables.emergency`](debian-13/etc/nftables.emergency)
