# Untrusted Input and Cookies

## Databases: SQL and relatives

Python:

```python
COLUMNS = {"name", "city", "sales"}
if column not in COLUMNS:
    raise ValueError("unknown column")
db.execute(f"SELECT name FROM customers ORDER BY {column}")
```

## Command line

Python:

```python
name = "plan.txt; echo Hello from a stranger"

# wrong: the shell reads the semicolon and starts a second command
subprocess.run(f"wc -c {name}", shell=True)

# right: without a shell, every argument on its own
subprocess.run(["wc", "-c", "--", name])
```

Python:

```text
wrong:   10 plan.txt
         Hello from a stranger
right:   wc: 'plan.txt; echo Hello from a stranger': No such file or directory
```

## Templates

Python, Jinja2:

```python
Template("Hello " + text).render()                  # wrong: Hello 49
Template("Hello {{ name }}").render(name=text)      # right: Hello {{ 7 * 7 }}
```

## Logs, emails, directories, spreadsheets

Python:

```text
12:35 WARNING login failed: guest
09:14 INFO login succeeded: jonas
```

## Cookies: the ID card in the browser

HTTP:

```text
Set-Cookie: session=Cz9i...; Path=/
```

HTTP:

```text
Cookie: session=Cz9i...
```

## What a good session cookie looks like

HTTP:

```text
Set-Cookie: __Host-session=Cz9i...; Path=/; Secure; HttpOnly; SameSite=Lax
```

## The second net: Content Security Policy

HTTP:

```text
Content-Security-Policy: default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'
```

## When the click is real, but the page is not

Python:

```text
https://shop.office.example/login?next=https://stranger.example
```

## An address from the user

Python:

```python
ALLOWED = {"logos.example.org"}
target = urlsplit(text)
if target.scheme != "https" or target.hostname not in ALLOWED:
    raise ValueError("target not allowed")
requests.get(f"https://{target.hostname}{target.path}", allow_redirects=False, timeout=5)
```

## A file name from the user

Python:

```python
folder = Path("/srv/plans").resolve()
target = (folder / name).resolve()        # resolves .. and links
if not target.is_relative_to(folder):
    raise ValueError("outside the folder")
```

## What you can do without the source code

admin, Debian 13:

```console
$ curl -sI http://10.10.30.10:3000
HTTP/1.1 200 OK
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
```

## Exercise: Securing a page piece by piece

admin, Debian 13, Python: [`testpage.py`](admin/testpage.py)

admin/web, Debian 13:

```console
$ scp testpage.py 10.10.30.10:
$ ssh 10.10.30.10
$ podman stop juice
$ python3 testpage.py
```

office, Debian 13: [`stranger.html`](office/stranger.html)

office, Debian 13:

```console
$ python3 -m http.server 8000
```
