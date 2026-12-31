# Keys and Certificates in Operation

## Check first, then trust: downloading OpenBSD

Proxmox VE:

```console
# apt install signify-openbsd
# wget https://cdn.openbsd.org/pub/OpenBSD/8.0/amd64/SHA256.sig
# wget https://cdn.openbsd.org/pub/OpenBSD/8.0/openbsd-80-base.pub
# signify-openbsd -C -p openbsd-80-base.pub -x SHA256.sig install80.iso
Signature Verified
install80.iso: OK
```

## The server shows its ID

admin, Debian 13, SSH:

```text
The authenticity of host '10.10.10.1 (10.10.10.1)' can't be established.
ED25519 key fingerprint is SHA256:...
Are you sure you want to continue connecting (yes/no/[fingerprint])?
```

OpenBSD 8.0:

```console
# ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

## You show your ID

admin, Debian 13, SSH:

```console
$ ssh-keygen -t ed25519 -C "jonas@admin"
Generating public/private ed25519 key pair.
Enter passphrase (empty for no passphrase):
```

admin, Debian 13, SSH:

```console
$ ssh-copy-id -i ~/.ssh/id_ed25519.pub jonas@10.10.10.1
```

admin, Debian 13, SSH:

```console
$ ssh jonas@10.10.10.1
```

fw, OpenBSD 8.0:

```text
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
```

fw, OpenBSD 8.0:

```console
# sshd -t
# rcctl restart sshd
```

## Telling the program the right certificate

admin, Debian 13:

```console
$ curl --cacert lab-certificate.pem https://web.lab.example/
```

## Certificates in the name system: DNSSEC and DANE

Linux, macOS:

```console
$ dig +short MX office.example
10 mail.hoster.example.
$ dig +short DS office.example
$ dig +short TLSA _25._tcp.mail.hoster.example
```

## Client certificates: the visitor shows an ID too

web, Debian 13, nginx:

```text
ssl_client_certificate /etc/nginx/lab-ca.pem;
ssl_verify_client      on;
```

OpenBSD 8.0, httpd:

```text
tls {
    certificate "/etc/ssl/web.crt"
    key         "/etc/ssl/private/web.key"
    client ca   "/etc/ssl/lab-ca.pem" crl "/etc/ssl/lab-ca.crl"
}
```

## Which service may call which?

web, Debian 13, nginx:

```text
map $ssl_client_s_dn $allowed {
    default            0;
    "CN=accounting"   1;
}
```

web, Debian 13, nginx:

```text
if ($allowed = 0) { return 403; }
```

## One device, several functions

Debian 13, YubiKey:

```console
$ ykman info
$ ykman fido access change-pin
$ ykman piv access change-pin
$ ykman piv access change-puk
$ ykman openpgp access change-pin
$ ykman openpgp access change-admin-pin
```

## SSH with a security key

admin, Debian 13, YubiKey:

```console
$ ssh-keygen -t ed25519-sk -O verify-required -C "jonas@yubikey-1"
$ ssh-copy-id -i ~/.ssh/id_ed25519_sk.pub jonas@10.10.10.1
```

fw, OpenBSD 8.0, SSH:

```text
PubkeyAuthOptions verify-required
```

## GPG keys on the YubiKey

Debian 13, YubiKey:

```console
$ ykman openpgp keys set-touch sig on
$ ykman openpgp keys set-touch enc on
```

## A register of keys and certificates

Debian 13, OpenSSL:

```console
$ openssl x509 -noout -enddate -in certificate.pem
```

## Exercise: Key instead of password, ID instead of trust

web, Debian 13, OpenSSL:

```console
$ openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 30 \
    -subj /CN=web.lab.example \
    -addext "subjectAltName=DNS:web.lab.example,IP:10.10.30.10" \
    -keyout key.pem -out certificate.pem
$ openssl s_server -accept 8443 -key key.pem -cert certificate.pem -www
```

web, Debian 13:

```console
$ curl https://web.lab.example:8443/
$ curl --cacert certificate.pem https://web.lab.example:8443/
$ curl --cacert certificate.pem https://localhost:8443/
```

web, Debian 13, OpenSSL:

```console
$ openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 365 \
    -subj /CN=Lab-CA -keyout ca.key -out ca.pem
$ openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
    -subj /CN=jonas -keyout jonas.key -out jonas.csr
$ printf 'basicConstraints=CA:FALSE\nkeyUsage=digitalSignature\nextendedKeyUsage=clientAuth\n' > client.ext
$ openssl x509 -req -in jonas.csr -CA ca.pem -CAkey ca.key -CAcreateserial \
    -days 90 -extfile client.ext -out jonas.pem
```

web, Debian 13, OpenSSL:

```console
$ openssl s_server -accept 8443 -key key.pem -cert certificate.pem \
    -CAfile ca.pem -Verify 1 -verify_return_error -www
```

web, Debian 13, OpenSSL:

```console
$ openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 30 \
    -subj /CN=jonas -keyout forged.key -out forged.pem
$ curl --cacert certificate.pem https://web.lab.example:8443/
$ curl --cacert certificate.pem --cert jonas.pem  --key jonas.key  https://web.lab.example:8443/
$ curl --cacert certificate.pem --cert forged.pem --key forged.key https://web.lab.example:8443/
```

web, Debian 13, OpenSSL: [`ca.cnf`](web/ca.cnf)

web, Debian 13, OpenSSL:

```console
$ touch index.txt && echo 01 > crlnumber
$ openssl ca -config ca.cnf -gencrl -out ca.crl
```

web, Debian 13, nginx:

```text
server {
    listen 10.10.30.10:8444 ssl;
    ssl_certificate        /etc/nginx/lab/certificate.pem;
    ssl_certificate_key    /etc/nginx/lab/key.pem;
    ssl_client_certificate /etc/nginx/lab/ca.pem;
    ssl_crl                /etc/nginx/lab/ca.crl;
    ssl_verify_client      on;
    # if ($allowed = 0) { return 403; }
    location / { return 200 "PDF for $ssl_client_s_dn\n"; }
}
```

web, Debian 13, OpenSSL:

```console
$ openssl ca -config ca.cnf -revoke accounting.pem
$ openssl ca -config ca.cnf -gencrl -out ca.crl
```
