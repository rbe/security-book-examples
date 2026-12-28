# Web Applications and OWASP

## A01: Broken Access Control

Python:

```python
# wrong: everybody who is logged in gets every invoice
invoice = load_invoice(nr)

# right: only their own, otherwise "not found"
invoice = load_invoice(nr, customer=session.customer)
```

## A05: Injection

Python:

```python
# wrong: the input becomes part of the command
query = f"SELECT name, role FROM users WHERE name = '{input_name}' AND password = '{pw}'"
```

Python, SQLite:

```text
unsafe: [('jonas', 'admin'), ('guest', 'guest')]
```

Python:

```python
# right: the input always stays text
query = "SELECT name, role FROM users WHERE name = ? AND password = ?"
db.execute(query, (input_name, pw))
```

Python, SQLite:

```text
safe:    []
```

## A10: Mishandling of Exceptional Conditions

Python:

```python
try:
    allowed = check_right(person, record)
except TimeoutError:
    allowed = False      # if in doubt no, and write it down
    log.warning("rights check cannot be reached")
```

## Testing with ZAP

admin, Debian 13, Podman:

```console
$ podman pull ghcr.io/zaproxy/zaproxy:stable
```

admin, Debian 13, Podman:

```console
$ mkdir -m 777 report
$ podman run --rm -v ./report:/zap/wrk/:rw ghcr.io/zaproxy/zaproxy:stable \
    zap-baseline.py -t http://10.10.30.10:3000 -r report.html
```
