# The Web Proxy as a Doorkeeper

## Step 1: The machine

Proxmox VE:

```console
# qm clone 900 232 --name proxy --full
# qm set 232 --memory 4096
# qm start 232
```

proxy, Debian 13:

```console
proxy# apt update
proxy# apt install clamav-daemon clamdscan \
    squid-openssl c-icap libc-icap-mod-virus-scan
proxy# systemctl disable --now squid c-icap
proxy$ podman pull ghcr.io/coreruleset/coraza-crs:4.25-caddy-alpine-lts
proxy$ podman pull docker.io/dexidp/dex:v2.46.1
proxy$ podman pull quay.io/oauth2-proxy/oauth2-proxy:v7.15.6
```

## Step 2: Rules and names

fw, OpenBSD 8.0, pf:

```text
proxy = "10.10.30.20"

# --- To the web proxy ---
pass in on { $lan $guest } inet proto tcp to $proxy port 443         # (16)
pass in on $lan inet proto tcp from $lan:network to $proxy port 3128 # (17)
pass in on $lan inet proto tcp from $admin to $proxy port 22         # (18)
```

proxy, Debian 13:

```text
10.10.30.20 shop.lab.example login.lab.example
```

## Step 3: A certificate

proxy, Debian 13, nginx:

```sh
mkdir -p /etc/nginx/lab && cd /etc/nginx/lab
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 365 \
    -subj "/CN=Lab CA" -keyout ca.key -out ca.pem
openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
    -subj "/CN=shop.lab.example" -keyout proxy.key -out proxy.csr
echo "subjectAltName=DNS:shop.lab.example,DNS:login.lab.example" > names
openssl x509 -req -in proxy.csr -CA ca.pem -CAkey ca.key -CAcreateserial \
    -days 300 -extfile names -out proxy.pem
```

## Step 4: The headers for the application

proxy, Debian 13, nginx: [`/etc/nginx/lab/headers.conf`](proxy/etc/nginx/lab/headers.conf)

## Step 5: What the proxy adds to the answers

proxy, Debian 13, nginx: [`/etc/nginx/lab/answers.conf`](proxy/etc/nginx/lab/answers.conf)

## Step 6: The proxy

proxy, Debian 13, nginx: [`/etc/nginx/conf.d/shop.conf`](proxy/etc/nginx/conf.d/shop.conf)

## Step 7: Closing the way past

web, Debian 13, nftables:

```text
    ip saddr 10.10.30.20 tcp dport { 443, 3000 } accept
```

## In the lab: Dex and OAuth2 Proxy

proxy, Debian 13, Podman: [`dex.yaml`](proxy/dex.yaml)

proxy, Debian 13, Podman: [`oauth2-proxy.cfg`](proxy/oauth2-proxy.cfg)

proxy, Debian 13, Podman:

```sh
podman secret create dex dex.yaml
podman secret create oauth oauth2-proxy.cfg
podman run -d --name dex -p 127.0.0.1:5556:5556 --cap-drop=all \
    --secret dex,uid=1001,mode=0400 \
    docker.io/dexidp/dex:v2.46.1 dex serve /run/secrets/dex
podman run -d --name login --network=host --cap-drop=all \
    --secret oauth,uid=65532,mode=0400 -v /etc/nginx/lab/ca.pem:/etc/lab/ca.pem:ro \
    quay.io/oauth2-proxy/oauth2-proxy:v7.15.6 --config=/run/secrets/oauth
```

## Detecting attack patterns

proxy, Debian 13, Coraza:

```sh
mkdir -p exceptions
podman run -d --name waf -p 127.0.0.1:8080:8080 -e BACKEND=10.10.30.10:3000 \
    -e CORAZA_RULE_ENGINE=DetectionOnly -v ./exceptions:/opt/coraza/config.d:ro \
    --cap-drop=all --cap-add=NET_BIND_SERVICE --security-opt no-new-privileges \
    ghcr.io/coreruleset/coraza-crs:4.25-caddy-alpine-lts
```

## Introducing it in four steps

proxy, Debian 13, Coraza: [`exceptions/search.conf`](proxy/exceptions/search.conf)

## Checking files from strangers

proxy, Debian 13, ClamAV:

```text
AlertEncrypted true
AlertExceedsMax true
```

proxy, Debian 13, ClamAV:

```sh
echo "Receipt-Test:0:*:$(printf LAB-TEST-FILE | od -An -tx1 | tr -d ' \n')" > /var/lib/clamav/lab.ndb
systemctl restart clamav-daemon
```

## An intake that checks

proxy, Debian 13, Python: [`/usr/local/bin/intake.py`](proxy/usr/local/bin/intake.py)

proxy, Debian 13: [`/etc/systemd/system/intake.service`](proxy/etc/systemd/system/intake.service)

proxy, Debian 13:

```sh
useradd --system --shell /usr/sbin/nologin receipts
install -d -o receipts -m 750 /srv/receipts
systemctl daemon-reload
systemctl enable --now intake
```

## In the lab: Squid with a virus scanner

proxy, Debian 13, Squid:

```sh
openssl req -x509 -newkey rsa:3072 -nodes -days 365 -subj "/CN=Inspection proxy of the office" \
    -addext basicConstraints=critical,CA:TRUE,pathlen:0 \
    -addext keyUsage=critical,keyCertSign,cRLSign \
    -keyout /etc/squid/inspect.key -out /etc/squid/inspect-ca.pem
cat /etc/squid/inspect.key /etc/squid/inspect-ca.pem > /etc/squid/inspect.pem
rm /etc/squid/inspect.key
chown root:proxy /etc/squid/inspect.pem
chmod 640 /etc/squid/inspect.pem
echo .bank.example > /etc/squid/do-not-open.txt
/usr/lib/squid/security_file_certgen -c -s /var/spool/squid/ssl_db -M 4MB
chown -R proxy: /var/spool/squid/ssl_db
```

proxy, Debian 13, Squid: [`/etc/squid/squid.conf`](proxy/etc/squid/squid.conf)

proxy, Debian 13, c-icap:

```sh
printf 'Include clamd_mod.conf\nInclude virus_scan.conf\n' >> /etc/c-icap/c-icap.conf
echo 'virus_scan.DefaultEngine clamd' >> /etc/c-icap/virus_scan.conf
sed -i 's/^START=no/START=yes/' /etc/default/c-icap
systemctl enable --now c-icap squid
```

## Exercise: Measure first, then believe

admin, Debian 13:

```console
$ curl --cacert ca.pem -b '__Host-login=...' \
    -H 'X-User: boss@lab.example' https://shop.lab.example/receipts/
```

admin, Debian 13:

```console
$ printf '%%PDF-1.4\nharmless\n' > good.pdf
$ printf '%%PDF-1.4\nLAB-TEST-FILE\n' > bad.pdf
$ curl --cacert ca.pem -b '__Host-login=...' --data-binary @bad.pdf \
    https://shop.lab.example/receipts/
```

admin, Debian 13:

```console
$ curl -v -x http://10.10.30.20:3128 --cacert inspect-ca.pem https://store.example/
$ curl -v -x http://10.10.30.20:3128 --cacert ca.pem https://bank.example/
```
