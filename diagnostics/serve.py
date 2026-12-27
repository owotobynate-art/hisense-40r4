#!/usr/bin/env python3
"""Phase 2 read-only diagnostic collector.

Run this on a computer on the SAME LAN as the TV, then open the printed URL
in the TV's web browser. It serves fingerprint.html and saves the JSON the
page sends back into ../results/. It never connects to the TV itself and
writes nothing to it.

Usage:  python3 serve.py [port]        (default 8080)
Stop:   Ctrl+C
"""
import json
import socket
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
PAGE = (HERE / "fingerprint.html").read_bytes()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/fingerprint.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(PAGE)))
            self.end_headers()
            self.wfile.write(PAGE)
            print(f"[serve] fingerprint page -> {self.client_address[0]}")
            return
        # Static files from the repo (diagnostics/, launcher/) so installed
        # tiles can load pages/icons from this computer.
        rel = self.path.split("?")[0].lstrip("/")
        target = (HERE.parent / rel).resolve()
        if (rel.startswith(("diagnostics/", "launcher/"))
                and rel.endswith((".html", ".png", ".js", ".css"))
                and target.is_file()
                and HERE.parent.resolve() in target.parents):
            body = target.read_bytes()
            ctype = ("text/html; charset=utf-8" if rel.endswith(".html")
                     else "image/png" if rel.endswith(".png")
                     else "application/octet-stream")
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            print(f"[serve] {rel} -> {self.client_address[0]}")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/collect":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self.send_error(400, "expected JSON")
            return
        RESULTS.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        out = RESULTS / f"fingerprint-{stamp}.json"
        out.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(f"[collect] saved {out}")
        print(f"          UA: {data.get('user_agent')}")
        print(f"          bridge names found: {len(data.get('vidaa_bridge_names', []))}")
        body = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # keep output readable
        pass


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # no traffic sent; just picks the LAN iface
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("40R4 diagnostic collector running.")
    print(f"On the TV browser, open:  http://{lan_ip()}:{port}/")
    print("Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
