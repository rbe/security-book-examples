# testpage.py: small page without protection. For the lab only!
# Every word on the command line switches one protection on:
#   python3 testpage.py escape csp httponly samesite post origin
import html, secrets, sys
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

on = set(sys.argv[1:])
sessions, comments, approvals = set(), [], []

class Page(BaseHTTPRequestHandler):
    def reply(self, status, text, *headers):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if "csp" in on:
            self.send_header("Content-Security-Policy", "default-src 'self'")
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(text.encode())

    def logged_in(self):
        cookie = SimpleCookie(self.headers.get("Cookie", "")).get("session")
        return cookie is not None and cookie.value in sessions

    def approve(self):
        origin = self.headers.get("Origin")
        if not self.logged_in():
            return self.reply(403, "Not logged in")
        if "origin" in on and origin != "http://" + self.headers["Host"]:
            return self.reply(403, "Foreign origin")
        approvals.append(origin)
        self.reply(200, f"Approved. So far: {len(approvals)}")

    def do_GET(self):
        if self.path == "/login":
            sessions.add(number := secrets.token_urlsafe(32))
            cookie = f"session={number}; Path=/"
            cookie += "; HttpOnly" if "httponly" in on else ""
            cookie += "; SameSite=Lax" if "samesite" in on else ""
            return self.reply(303, "", ("Set-Cookie", cookie), ("Location", "/"))
        if self.path == "/approve":
            return self.reply(405, "Only with POST") if "post" in on else self.approve()
        if self.path != "/":
            return self.reply(404, "Not found")

        show = html.escape if "escape" in on else str
        text = (
            "<!DOCTYPE html><title>Test page</title>"
            f"<p>Logged in: {'yes' if self.logged_in() else 'no'},  "
            f"Approvals: {len(approvals)}, <a href='/login'>log in</a></p>"
            "<form method='post' action='/approve'><button>Approve</button></form>"
            "<form method='post' action='/comment'><input name='text' size='70'>"
            "<button>Send</button></form>")
        self.reply(200, text + "".join(f"<p>{show(c)}</p>" for c in comments))

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        if self.path == "/approve":
            return self.approve()
        comments.append(parse_qs(body).get("text", [""])[0])
        self.reply(303, "", ("Location", "/"))

ThreadingHTTPServer(("", 3000), Page).serve_forever()
