import json
import os
import subprocess
import sys
import traceback

from pool import CONFIG, MODELS, Worker


def gpu_used():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=30, check=True).stdout
        return int(out.split()[0])
    except Exception:
        return None


def run(model_id):
    model = MODELS[model_id]
    folder = f"/lab/out/samples/{model_id}"
    os.makedirs(folder, exist_ok=True)
    result = {"id": model_id, "device": model["device"], "ci_job_running": os.environ.get("CI_BUSY", "0") != "0", "clips": []}
    result["weights_mb"] = round(sum(os.path.getsize(os.path.join(root, name))
                                     for root, _, names in os.walk(f"/lab/models/{model_id}") if ".cache" not in root
                                     for name in names) / 1e6, 1)
    try:
        before = gpu_used()
        worker = Worker(model_id)
        result["load_s"] = worker.ready["load_s"]
        fixed = CONFIG["sentences"][0]
        probe = f"{folder}/probe.wav"
        result["first_s"] = worker.say(fixed, model["voices"][0], probe)["gen_s"]
        timed = [worker.say(fixed, model["voices"][0], probe) for _ in range(3)]
        os.remove(probe)
        result["gen_s"] = min(reply["gen_s"] for reply in timed)
        result["audio_s"] = timed[0]["audio_s"]
        for voice in model["voices"]:
            for number, text in enumerate(CONFIG["sentences"], 1):
                name = f"{voice}-{number}.wav"
                reply = worker.say(text, voice, f"{folder}/{name}")
                result["clips"].append({"file": name, "voice": voice, "sentence": number, **reply})
        last = result["clips"][-1]
        result["ram_mb"] = last.get("ram_mb")
        result["vram_mb"] = max((clip.get("vram_mb", 0) for clip in result["clips"]), default=0) or None
        after = gpu_used()
        result["gpu_delta_mb"] = None if before is None or after is None else after - before
        result["works"] = True
        worker.close()
    except Exception:
        result["works"] = False
        result["error"] = traceback.format_exc()[-3000:]
    with open(f"{folder}/result.json", "w") as out:
        json.dump(result, out, indent=2)
    print(json.dumps({key: value for key, value in result.items() if key != "clips"}, indent=2))
    sys.exit(0 if result["works"] else 1)


run(sys.argv[1])
