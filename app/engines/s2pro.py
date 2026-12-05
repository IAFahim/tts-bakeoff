import atexit
import base64
import ctypes
import subprocess
import time
import urllib.request
import json
import os
from pathlib import Path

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

    def synth(text, voice, seed=1, n_predict=1000, ref_audio=None, ref_text=None):
        prompt = text
        if ref_audio is None and not text.startswith("<|speaker:"):
            prompt = f"<|speaker:{voice.split('_')[-1]}|>{text}"
        payload = {"input": prompt, "n_predict": n_predict, "seed": seed}
        if ref_audio is not None:
            payload["speaker_ref_b64"] = base64.b64encode(Path(ref_audio).read_bytes()).decode("ascii")
            if ref_text is not None:
                payload["speaker_ref_text"] = ref_text
        body = json.dumps(payload).encode()
        request = urllib.request.Request(BASE + "/tts", body, {"Content-Type": "application/json"})
        return urllib.request.urlopen(request, timeout=600).read()

    return synth
