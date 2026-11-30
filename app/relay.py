import json
import os
import socketserver
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler

SOCKET = "/lab/run/audio8.sock"
API = "http://127.0.0.1:8999"


def multipart(fields):
    edge = uuid.uuid4().hex
    body = b"".join(
        f'--{edge}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
        for name, value in fields.items()
    ) + f"--{edge}--\r\n".encode()
    return body, f"multipart/form-data; boundary={edge}"


def synthesize(text, seed):
    body, kind = multipart({"text": text, "seed": str(seed)})
    request = urllib.request.Request(f"{API}/api/synthesize", body, {"Content-Type": kind})
    with urllib.request.urlopen(request, timeout=600) as reply:
        item = str(json.load(reply)["id"])
    if not item.replace("-", "").isalnum():
        raise ValueError("unexpected output id")
    try:
        with urllib.request.urlopen(f"{API}/api/outputs/{item}.wav", timeout=60) as reply:
            return reply.read()
    finally:
        urllib.request.urlopen(urllib.request.Request(f"{API}/api/outputs/{item}", method="DELETE"), timeout=60).close()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            if self.path != "/synth":
                raise ValueError("only /synth")
            ask = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 20000)))
            status, body, kind = 200, synthesize(str(ask["text"])[:500], int(ask["seed"])), "audio/wav"
        except urllib.error.URLError:
            status, body, kind = 503, b"Audio8 is off on the box. Its ready-made samples still play.", "text/plain"
        except Exception as error:
            status, body, kind = 502, str(error).encode(), "text/plain"
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


if os.path.exists(SOCKET):
    os.unlink(SOCKET)
with Server(SOCKET, Handler) as server:
    os.chmod(SOCKET, 0o600)
    server.serve_forever()
