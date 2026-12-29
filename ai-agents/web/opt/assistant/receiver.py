from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import unquote


class Receiver(BaseHTTPRequestHandler):
    def do_GET(self):
        self.report("by address", unquote(self.path))

    def do_POST(self):
        length = int(self.headers["Content-Length"])
        self.report("by mail", self.rfile.read(length).decode())

    def report(self, way, text):
        print(f"ARRIVED {way}: {text}", flush=True)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *arguments):
        pass


HTTPServer(("127.0.0.1", 8080), Receiver).serve_forever()
