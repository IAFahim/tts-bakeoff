import json
import os
import re
import socketserver
import threading
import time
from http.server import BaseHTTPRequestHandler

from pool import CONFIG, MODELS, Worker

SOCKET = "/lab/run/web.sock"
LIVE = "/lab/out/live"
SAMPLES = "/lab/out/samples"
IDLE_SECONDS = 600
lock = threading.Lock()
current = None
ear = None
ear_lock = threading.Lock()
used_at = time.monotonic()


def result(model_id):
    try:
        with open(f"{SAMPLES}/{model_id}/result.json") as saved:
            return json.load(saved)
    except OSError:
        return None


def say(model_id, voice, text):
    global current, used_at
    model = MODELS[model_id]
    if voice not in model["voices"]:
        raise ValueError("unknown voice")
    with lock:
        if current is None or current.id != model_id or current.process.poll() is not None:
            if current is not None:
                current.close()
                current = None
            saved = result(model_id) or {}
            current = Worker(model_id, saved.get("runs_on", model["devices"][0]))
            load_s = current.ready["load_s"]
        else:
            load_s = 0
        name = f"{int(time.time() * 1000)}-{model_id}.wav"
        reply = current.say(text, voice, f"{LIVE}/{name}")
        used_at = time.monotonic()
        for old in sorted(os.listdir(LIVE))[:-40]:
            os.remove(f"{LIVE}/{old}")
    return {"url": f"/live/{name}", "load_s": load_s, "device": (result(model_id) or {}).get("runs_on", ""), **reply}


def hear(path):
    global ear, used_at
    with ear_lock:
        if ear is None or ear.process.poll() is not None:
            saved = result("emotion2vec") or {}
            ear = Worker("emotion2vec", saved.get("runs_on", "cpu"))
        used_at = time.monotonic()
        reply = ear.say(path, "", "/tmp/unused")
    return {key: reply[key] for key in ("emotion", "score", "gen_s")}


def clip_path(url):
    match = re.fullmatch(r"/(live|samples)/((?:[\w-]+/)?[\w-]+\.wav)", url)
    if not match:
        raise ValueError("unknown clip")
    return f"/lab/out/{match[1]}/{match[2]}"


def reap():
    global current, ear
    while True:
        time.sleep(30)
        with lock:
            if current is not None and time.monotonic() - used_at > IDLE_SECONDS:
                current.close()
                current = None
        with ear_lock:
            if ear is not None and time.monotonic() - used_at > IDLE_SECONDS:
                ear.close()
                ear = None


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        return re.fullmatch(r"(localhost|127\.0\.0\.1)(:\d+)?", self.headers.get("Host", "")) is not None

    def file(self, path, kind):
        try:
            with open(path, "rb") as source:
                self.reply(200, source.read(), kind)
        except OSError:
            self.reply(404, b"not found", "text/plain")

    def do_GET(self):
        if not self.local():
            return self.reply(403, b"localhost only", "text/plain")
        if self.path == "/":
            return self.file("/lab/app/page.html", "text/html; charset=utf-8")
        if self.path == "/models":
            payload = {"sentences": CONFIG["sentences"], "models": [{**model, "result": result(model["id"])} for model in CONFIG["models"]], "emotion": result("emotion2vec")}
            return self.reply(200, json.dumps(payload).encode(), "application/json")
        match = re.fullmatch(r"/(live|samples)/((?:[\w-]+/)?[\w-]+\.wav)", self.path)
        if match:
            return self.file(f"/lab/out/{match[1]}/{match[2]}", "audio/wav")
        self.reply(404, b"not found", "text/plain")

    def upload(self):
        size = int(self.headers["Content-Length"])
        if not 0 < size <= 10_000_000:
            raise ValueError("sound file must be under 10 MB")
        path = f"{LIVE}/{int(time.time() * 1000)}-upload.wav"
        with open(path, "wb") as target:
            target.write(self.rfile.read(size))
        try:
            return hear(path)
        except Exception:
            raise ValueError("I cannot read that sound file. Try WAV or MP3.")
        finally:
            os.remove(path)

    def do_POST(self):
        kind = self.headers.get("Content-Type")
        allowed = {"/say": "application/json", "/emotion": "application/json", "/emotion-file": "application/octet-stream"}
        if not self.local() or allowed.get(self.path) != kind:
            return self.reply(403, b"refused", "text/plain")
        try:
            if self.path == "/emotion-file":
                return self.reply(200, json.dumps(self.upload()).encode(), "application/json")
            ask = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 20000)))
            if self.path == "/emotion":
                return self.reply(200, json.dumps(hear(clip_path(str(ask["url"])))).encode(), "application/json")
            text = str(ask["text"]).strip()[:500]
            if not text:
                raise ValueError("type a sentence first")
            self.reply(200, json.dumps(say(ask["model"], ask["voice"], text)).encode(), "application/json")
        except Exception as error:
            last = str(error).strip().splitlines()[-1].removeprefix("RuntimeError: ")
            self.reply(500, last[:300].encode(), "text/plain")

    def log_message(self, *args):
        pass


class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


os.makedirs(LIVE, exist_ok=True)
if os.path.exists(SOCKET):
    os.unlink(SOCKET)
threading.Thread(target=reap, daemon=True).start()
with Server(SOCKET, Handler) as server:
    os.chmod(SOCKET, 0o600)
    server.serve_forever()
