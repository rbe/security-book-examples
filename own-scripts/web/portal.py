from http.server import BaseHTTPRequestHandler, HTTPServer

class Portal(BaseHTTPRequestHandler):
    def do_POST(self):
        text = self.rfile.read(int(self.headers["Content-Length"])).decode()
        known = self.headers["Authorization"] == "Bearer lab-token"
        print("known sender" if known else "REFUSED", len(text), "characters")
        self.send_response(200 if known else 403)
        self.end_headers()

HTTPServer(("127.0.0.1", 8080), Portal).serve_forever()
