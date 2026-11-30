import http.client
import json
import socket


class Relay(http.client.HTTPConnection):
    def __init__(self):
        super().__init__("relay", timeout=600)

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect("/lab/run/audio8.sock")


def load():
    def synth(text, voice):
        link = Relay()
        link.request("POST", "/synth", json.dumps({"text": text, "seed": int(voice.split("-")[1])}))
        reply = link.getresponse()
        body = reply.read()
        link.close()
        if reply.status != 200:
            raise RuntimeError(body.decode(errors="replace")[:300])
        return body

    return synth
