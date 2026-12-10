import os
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.environ.get("PORT", "8000"))
CHAO_URL = os.environ.get("CHAO_URL", "http://localhost:8001")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/live":
            self.responder(200, "ok")
        elif self.path == "/hola":
            try:
                with urllib.request.urlopen(f"{CHAO_URL}/chao", timeout=3) as r:
                    chao = r.read().decode()
                self.responder(200, f"hola -> {chao}")
            except Exception as e:
                self.responder(502, f"hola -> error llamando a ms-chao: {e}")
        else:
            self.responder(404, "no encontrado")

    def responder(self, code, texto):
        body = texto.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
