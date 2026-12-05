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
    total = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    children, hwm = {}, {}
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        try:
            text = open(f"/proc/{entry}/status").read()
        except OSError:
            continue
        ppid = kb = 0
        for line in text.splitlines():
            if line.startswith("PPid:"):
                ppid = int(line.split()[1])
            elif line.startswith("VmHWM:"):
                kb = int(line.split()[1])
        pid = int(entry)
        children.setdefault(ppid, []).append(pid)
        hwm[pid] = kb
    stack = list(children.get(os.getpid(), ()))
    while stack:
        pid = stack.pop()
        total += hwm.get(pid, 0)
        stack.extend(children.get(pid, ()))
    return {"ram_mb": round(total / 1024)}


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
        audio = synth(ask["text"], ask["voice"], **ask.get("options", {}))
        took = time.perf_counter() - started
        if isinstance(audio, dict):
            send({"ok": True, "gen_s": round(took, 3), **audio, **memory()})
            continue
        with open(ask["out"], "wb") as target:
            target.write(audio)
        with wave.open(io.BytesIO(audio)) as clip:
            seconds = clip.getnframes() / clip.getframerate()
        send({"ok": True, "gen_s": round(took, 3), "audio_s": round(seconds, 2), **memory()})
    except Exception:
        send({"ok": False, "error": traceback.format_exc()[-2000:]})
