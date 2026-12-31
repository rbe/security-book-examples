# Responding and Improving

## Step 2: Contain

fw, OpenBSD 8.0, pf:

```console
# mkdir -p -m 700 /var/incident && cd /var/incident
# pfctl -t blocked -T show > blocked.txt
# pfctl -t blocked -T add 10.10.30.10
# pfctl -vss > states.txt
```

fw, OpenBSD 8.0, pf:

```console
# pfctl -k 10.10.30.10
# pfctl -k 0.0.0.0/0 -k 10.10.30.10
```

Debian 13, nftables:

```console
# mkdir -p -m 700 /var/incident && cd /var/incident
# nft list ruleset > ruleset.txt
# nft add element inet fw blocked { 10.10.30.10 }
# nft insert rule inet fw forward ip daddr 10.10.30.10 drop
# conntrack -L > states.txt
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
# cp /var/log/pflog* /var/incident/
```

loghost, Debian 13:

```console
# touch /etc/keep-logs
```

admin, Debian 13:

```console
$ sha256sum * > checksums.txt
```

## A ruleset for the emergency

fw, OpenBSD 8.0, pf: [`/etc/pf.emergency`](fw/etc/pf.emergency)

fw, OpenBSD 8.0, pf:

```console
# mkdir -p -m 700 /var/incident && cd /var/incident
# pfctl -t blocked -T show > blocked-all.txt
# pfctl -vss > states-all.txt
# pfctl -nf /etc/pf.emergency && pfctl -f /etc/pf.emergency
```

fw, OpenBSD 8.0, pf:

```console
# pfctl -k 10.10.20.0/24
# pfctl -k 0.0.0.0/0 -k 10.10.20.0/24
# pfctl -k 10.10.30.0/24
# pfctl -k 0.0.0.0/0 -k 10.10.30.0/24
```

Debian 13, nftables: [`/etc/nftables.emergency`](debian-13/etc/nftables.emergency)

Debian 13, nftables:

```console
# nft list ruleset > /var/incident/ruleset-all.txt
# conntrack -L > /var/incident/states-all.txt
# nft -f /etc/nftables.emergency
```
