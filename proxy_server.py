"""
Local proxy server for BanhcanhBeoBum UI.
Serves ui/index.html and proxies /invocations to the AgentBase endpoint.
Run: python proxy_server.py
Open: http://localhost:8000
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.request
import urllib.error
import os
import sys

AGENT_ENDPOINT = (
    "https://endpoint-b12cfeb9-375f-4bbf-80d4-a04d017cd95c"
    ".agentbase-runtime.aiplatform.vngcloud.vn/invocations"
)
UI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")
PORT = int(os.environ.get("PORT", 8000))


class ProxyHandler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header(
            "Access-Control-Allow-Headers",
            "Content-Type, X-GreenNode-AgentBase-User-Id, X-GreenNode-AgentBase-Session-Id",
        )

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            path = os.path.join(UI_DIR, "index.html")
            try:
                with open(path, "rb") as f:
                    body = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except FileNotFoundError:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"ui/index.html not found")
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path != "/invocations":
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        req = urllib.request.Request(AGENT_ENDPOINT, data=body, method="POST")
        req.add_header("Content-Type", "application/json")
        user_id = self.headers.get("X-GreenNode-AgentBase-User-Id", "")
        session_id = self.headers.get("X-GreenNode-AgentBase-Session-Id", "")
        if user_id:
            req.add_header("X-GreenNode-AgentBase-User-Id", user_id)
        if session_id:
            req.add_header("X-GreenNode-AgentBase-Session-Id", session_id)

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                resp_body = resp.read()
                status = resp.status
        except urllib.error.HTTPError as e:
            resp_body = e.read()
            status = e.code
        except Exception as e:
            self.send_response(502)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(f'{{"error": "{e}"}}'.encode())
            return

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self._cors()
        self.end_headers()
        self.wfile.write(resp_body)

    def log_message(self, fmt, *args):
        print(f"  {self.address_string()} {fmt % args}")


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), ProxyHandler)
    print(f"\n  BanhcanhBeoBum UI  →  http://localhost:{PORT}")
    print("  Ctrl+C to stop\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        sys.exit(0)
