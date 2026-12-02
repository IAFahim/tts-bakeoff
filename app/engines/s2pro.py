import atexit
import ctypes
import subprocess
import time
import urllib.request
import json
import os

from . import DEVICE, THREADS

PORT = 8100 + os.getpid() % 1000
BASE = f"http://127.0.0.1:{PORT}"
MODEL = "/lab/models/s2pro"


def load():
    env = dict(os.environ, LD_LIBRARY_PATH="/lab/src/llamacpp")
    if DEVICE != "cuda":
        env["CUDA_VISIBLE_DEVICES"] = ""
    cmd = ["/lab/src/llamacpp/llama-server", "-m", f"{MODEL}/s2-pro-Q8_0.gguf", "-mm", f"{MODEL}/mmproj-s2-pro-BF16.gguf",
           "--host", "127.0.0.1", "--port", str(PORT), "-c", "2048", "-t", str(THREADS), "-ngl", "99" if DEVICE == "cuda" else "0"]
    try:
        urllib.request.urlopen(BASE + "/health", timeout=1).read()
        raise RuntimeError(f"port {PORT} is already taken by an old llama-server")
    except OSError:
        pass
    die_with_worker = lambda: ctypes.CDLL("libc.so.6").prctl(1, 9)  # PR_SET_PDEATHSIG, SIGKILL
    log = f"/tmp/s2pro-{PORT}.log"
    with open(log, "w") as err:
        server = subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=err, preexec_fn=die_with_worker)
    atexit.register(server.kill)
    for _ in range(300):
        if server.poll() is not None:
            raise RuntimeError("llama-server stopped: " + open(log).read()[-1500:])
        try:
            urllib.request.urlopen(BASE + "/health", timeout=2).read()
            break
        except Exception:
            time.sleep(1)
    else:
        raise RuntimeError("llama-server did not start")

    def synth(text, voice):
        body = json.dumps({"input": f"<|speaker:{voice.split('_')[-1]}|>{text}", "n_predict": 1000, "seed": 1}).encode()
        request = urllib.request.Request(BASE + "/tts", body, {"Content-Type": "application/json"})
        return urllib.request.urlopen(request, timeout=600).read()

    return synth
