"""HTTP-only host fixture (8716) and untrusted TLS (8717), loopback-only.

Instrumentation opt-in maps exact .invalid fixture names to device loopback.
Reverse 8716/8717 plus existing Shield servers on 8711/8712. No certificate is
installed/trusted. TLS attempts on 8716 stall >2.2s to expose unwanted HTTP probes.
"""
import argparse
import json
import socket
import ssl
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "logs/fixtures/http-exceptions.jsonl"
LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def handle(self):
        self.connection.settimeout(10)
        if not isinstance(self.connection, ssl.SSLSocket) and self.connection.recv(1, socket.MSG_PEEK) == b"\x16":
            time.sleep(3.5)
            self.connection.sendall(b"HTTP/1.1 400 Bad Request\r\nConnection: close\r\nContent-Length: 0\r\n\r\n")
            return
        super().handle()

    def do_GET(self):
        url = urlsplit(self.path)
        query = parse_qs(url.query)
        run = query.get("run", [""])[0]
        row = {"t": time.time(), "host": self.headers.get("Host", ""), "path": self.path}
        with LOCK:
            LOG.parent.mkdir(parents=True, exist_ok=True)
            with LOG.open("a", encoding="utf-8") as output:
                output.write(json.dumps(row) + "\n")
        if url.path == "/redirect":
            self.send_response(302)
            self.send_header("Location", f"http://two.vh-http.invalid:8716/page?run={run}")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if url.path == "/control/check":
            body = b"ok"
        elif url.path == "/private-subresources":
            body = ("<!doctype html><title>Private transport fixture</title>"
                    "<iframe src='http://one.vh-http.invalid:8716/page?run=httpprivateframe'></iframe>"
                    "<img src='http://one.vh-http.invalid:8716/image?run=httpprivateimage'>"
                    "<script src='http://one.vh-http.invalid:8716/script?run=httpprivatescript'></script>"
                    "<script>fetch('http://one.vh-http.invalid:8716/fetch?run=httpprivatefetch').catch(()=>{});"
                    "new WebSocket('ws://one.vh-http.invalid:8716/ws?run=httpprivatews');</script>").encode()
        else:
            body = (f"<!doctype html><html><head><title>HTTP fixture {run}</title></head><body>"
                    f"<h1>Allowed HTTP fixture {run}</h1>"
                    f"<img src='http://127.0.0.1:8712/ok/photo.gif?run={run}'>"
                    f"<img src='http://127.0.0.1:8712/ads/pixel.gif?run={run}'>"
                    f"<script src='http://127.0.0.1:8712/track/script.js?run={run}'></script>"
                    "</body></html>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cert", required=True)
    parser.add_argument("--key", required=True)
    args = parser.parse_args()
    http = ThreadingHTTPServer(("127.0.0.1", 8716), Handler)
    other_port = ThreadingHTTPServer(("127.0.0.1", 8718), Handler)
    tls = ThreadingHTTPServer(("127.0.0.1", 8717), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(args.cert, args.key)
    tls.socket = context.wrap_socket(tls.socket, server_side=True)
    threading.Thread(target=tls.serve_forever, daemon=True).start()
    threading.Thread(target=other_port.serve_forever, daemon=True).start()
    print("HTTP fixtures ready: loopback 8716/8718 (HTTP only), 8717 (untrusted TLS)", flush=True)
    try:
        http.serve_forever()
    finally:
        http.server_close()
        other_port.shutdown()
        other_port.server_close()
        tls.shutdown()
        tls.server_close()


if __name__ == "__main__":
    main()
