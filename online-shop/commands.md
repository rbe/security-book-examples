# A Shop That Does Not Know Its Customers

## An identifier for every purpose

Debian 13, Python:

```console
$ python3 - <<'EOF'
import hashlib
stolen = hashlib.sha256(b"helga.petersen@post.example").hexdigest()
tries = 0
for first in ("anna", "ole", "helga", "mira"):
    for last in ("lindner", "petersen", "hansen"):
        for sep in (".", "", "-"):
            tries += 1
            mail = f"{first}{sep}{last}@post.example"
            if hashlib.sha256(mail.encode()).hexdigest() == stolen:
                print(mail, "after", tries, "tries")
EOF
helga.petersen@post.example after 22 tries
```

## In the network

fw, OpenBSD 8.0, pf:

```text
pass in log quick on $dmz inet proto tcp from $web to $registry port 8445
```

Debian 13, nftables:

```text
iifname $dmz ip saddr $web ip daddr $registry tcp dport 8445 log prefix "registry: " accept
```

## The model

web, Debian 13, Python: [`/home/registry/registry.py`](web/home/registry/registry.py)

## Exercise: Play the stolen shop

web, Debian 13:

```console
web# apt install curl openssl python3
web# useradd -m -s /bin/bash registry
web# useradd -m -s /bin/bash shop
web# chmod 700 /home/registry /home/shop
web# su - registry
```

web, Debian 13:

```console
$ K="-newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes"
$ openssl req -x509 $K -days 365 -subj /CN=Shop-CA -keyout ca.key -out ca.pem \
    -addext keyUsage=critical,keyCertSign,cRLSign
$ printf 'extendedKeyUsage=serverAuth,clientAuth\nsubjectAltName=DNS:localhost\n' > ext
$ for n in registry shop shipping; do
    openssl req $K -subj /CN=$n -keyout $n.key -out $n.csr
    openssl x509 -req -in $n.csr -CA ca.pem -CAkey ca.key -CAcreateserial \
      -days 90 -extfile ext -out $n.pem
  done
```

web, Debian 13:

```console
$ python3 registry.py add "Aunt Helga" "Deichweg 3" 1950-04-02
$ python3 registry.py add "Lena" "Hafenstr. 1" 2012-06-01
$ printf 'pay-1,1290\npay-2,100\npay-3,890\n' > paid.csv
$ python3 registry.py
```

web, Debian 13:

```console
web# cd /home/registry
web# install -o shop -m 600 ca.pem shop.pem shop.key /home/shop/
web# su - shop
$ ask() { curl -s -w '%{http_code}\n' --cacert ca.pem --cert shop.pem \
    --key shop.key -d "$2" "https://localhost:8445/$1"; }
```

web, Debian 13:

```console
$ ask adult '{"id":"IDENTIFIER"}'
$ ask adult '{"id":"IDENTIFIER-OF-LENA"}'
$ ask adult '{"id":"does-not-exist"}'
$ ask order '{"id":"IDENTIFIER","item":"wine-0815","payment":"pay-1"}'
$ ask order '{"id":"IDENTIFIER","item":"wine-0815","payment":"pay-1"}'
$ ask order '{"id":"IDENTIFIER","item":"wine-0815","payment":"pay-2"}'
$ ask label '{"id":"IDENTIFIER"}'
$ echo "IDENTIFIER,wine-0815,pay-1" >> orders.csv
```

web, Debian 13:

```console
$ for i in $(seq 40); do ask adult "{\"id\":\"probe-$i\"}"; done | grep -E '^[0-9]+$' | uniq -c
$ for i in $(seq 8); do ask adult '{"id":"IDENTIFIER"}'; done
```

web, Debian 13:

```console
$ python3 registry.py forget IDENTIFIER
$ grep -a -c Helga registry.db
$ cat invoices.csv
$ cp registry.db copy.db
```

web, Debian 13, Python:

```python
def known(nr, _):
    row = db.execute("select 1 from sale where nr=?", (nr,)).fetchone()
    return {"ok": bool(row)}
```
