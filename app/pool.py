import json
import os
import select
import subprocess
import time

CONFIG = json.load(open("/lab/app/models.json"))
MODELS = {model["id"]: model for model in CONFIG["models"] + CONFIG["listeners"]}


def gpu_memory():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.free", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=30, check=True).stdout
        used, free = out.split(",")
        return int(used), int(free)
    except Exception:
        return None


class Worker:
    def __init__(self, model_id, device, threads=4):
        model = MODELS[model_id]
        self.id = model_id
        self.process = subprocess.Popen(
            [model["python"], "/lab/app/worker.py", model_id],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
            env={**os.environ, "ENGINE_DEVICE": device, "ENGINE_THREADS": str(threads), "OMP_NUM_THREADS": str(threads)},
        )
        self.ready = self.read(900)
        if not self.ready.get("ready"):
            self.close()
            raise RuntimeError(self.ready.get("error", "worker did not start"))

    def read(self, seconds):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if select.select([self.process.stdout], [], [], 1)[0]:
                line = self.process.stdout.readline()
                if line:
                    return json.loads(line)
                break
        self.close()
        raise RuntimeError(f"{self.id}: no answer (crashed or timed out)")

    def say(self, text, voice, out, **options):
        self.process.stdin.write(json.dumps({"text": text, "voice": voice, "out": os.fspath(out), "options": options}) + "\n")
        self.process.stdin.flush()
        reply = self.read(900)
        if not reply.get("ok"):
            raise RuntimeError(reply.get("error", "failed"))
        return reply

    def close(self):
        if self.process.poll() is None:
            self.process.kill()
            self.process.wait()
