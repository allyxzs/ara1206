import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .core import DEMO, diagnose
PORT = 12060
PAGE = (Path(__file__).resolve().parents[2] / "web" / "page.html").read_text(encoding="utf-8")

def route(method, path, body=b""):
    if method == "GET" and path == "/":
        return 200, "text/html; charset=utf-8", PAGE.encode()
    if method == "GET" and path == "/api/health":
        return 200, "application/json", json.dumps({"ok": True, "agente": "ara1206", "porta": PORT}).encode()
    if method == "GET" and path == "/api/demo":
        return 200, "application/json", json.dumps({"input": DEMO, **diagnose(DEMO)}).encode()
    if method == "POST" and path == "/api/diagnose":
        try:
            return 200, "application/json", json.dumps(diagnose(json.loads(body))).encode()
        except Exception as e:
            return 400, "application/json", json.dumps({"error": str(e)}).encode()
    return 404, "application/json", b'{"error": "not found"}'

class Handler(BaseHTTPRequestHandler):
    def _go(self, method):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0)) if method == "POST" else b""
        code, ctype, payload = route(method, self.path, body)
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(payload))); self.end_headers()
        self.wfile.write(payload)
    def do_GET(self): self._go("GET")
    def do_POST(self): self._go("POST")
    def log_message(self, *a): pass

def serve():
    print(f"ARA 1206 Customer Service Consultant at http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
