import importlib
import io
import json
import os
import resource
import sys
import time
import traceback
import wave

channel = os.fdopen(os.dup(1), "w")
os.dup2(2, 1)
sys.path.insert(0, "/lab/app")


def send(message):
    channel.write(json.dumps(message) + "\n")
    channel.flush()


def memory():
    used = {"ram_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)}
    torch = sys.modules.get("torch")
    if torch is not None and torch.cuda.is_available() and torch.cuda.is_initialized():
        used["vram_mb"] = round(torch.cuda.max_memory_reserved() / 1048576)
    return used


try:
    started = time.perf_counter()
    synth = importlib.import_module("engines." + sys.argv[1]).load()
    send({"ready": True, "load_s": round(time.perf_counter() - started, 2)})
except Exception:
    send({"ready": False, "error": traceback.format_exc()[-2000:]})
    sys.exit(1)

for line in sys.stdin:
    ask = json.loads(line)
    try:
        started = time.perf_counter()
        audio = synth(ask["text"], ask["voice"])
        took = time.perf_counter() - started
        with open(ask["out"], "wb") as target:
            target.write(audio)
        with wave.open(io.BytesIO(audio)) as clip:
            seconds = clip.getnframes() / clip.getframerate()
        send({"ok": True, "gen_s": round(took, 3), "audio_s": round(seconds, 2), **memory()})
    except Exception:
        send({"ok": False, "error": traceback.format_exc()[-2000:]})
