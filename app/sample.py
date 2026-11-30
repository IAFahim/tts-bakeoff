import json
import os
import sys
import traceback

from pool import CONFIG, MODELS, Worker, gpu_memory

GPU_MUST_BE_THIS_MUCH_FASTER = 0.8


def weights_mb(model_id):
    total = sum(os.path.getsize(os.path.join(root, name))
                for root, _, names in os.walk(f"/lab/models/{model_id}") if ".cache" not in root
                for name in names if not os.path.islink(os.path.join(root, name)))
    return round(total / 1e6, 1)


def measure(model, device, probe, text=None, voice=None):
    text = CONFIG["sentences"][0] if text is None else text
    voice = model["voices"][0] if voice is None else voice
    before = gpu_memory()
    worker = Worker(model["id"], device)
    try:
        first = worker.say(text, voice, probe)
        timed = [worker.say(text, voice, probe) for _ in range(3)]
        after = gpu_memory()
        used = None
        if device == "cuda" and before and after and not model.get("live_service"):
            used = after[0] - before[0]
        return {"works": True, "load_s": worker.ready["load_s"], "first_s": first["gen_s"],
                "gen_s": min(reply["gen_s"] for reply in timed), "audio_s": timed[0]["audio_s"],
                "vram_mb": used, "ram_mb": None if model.get("live_service") else timed[-1]["ram_mb"]}
    finally:
        worker.close()
        os.path.exists(probe) and os.remove(probe)


def choose(timings):
    good = {device: entry for device, entry in timings.items() if entry["works"]}
    if {"cuda", "cpu"} <= set(good):
        return "cuda" if good["cuda"]["gen_s"] < good["cpu"]["gen_s"] * GPU_MUST_BE_THIS_MUCH_FASTER else "cpu"
    return next(iter(good), None)


def run(model_id):
    model = MODELS[model_id]
    folder = f"/lab/out/samples/{model_id}"
    os.makedirs(folder, exist_ok=True)
    result = {"id": model_id, "ci_job_running": os.environ.get("CI_BUSY", "0") != "0",
              "weights_mb": weights_mb(model_id), "timings": {}, "clips": []}
    for device in model["devices"]:
        try:
            result["timings"][device] = measure(model, device, f"{folder}/probe.wav")
        except Exception:
            result["timings"][device] = {"works": False, "error": traceback.format_exc()[-3000:]}
        print(device, json.dumps(result["timings"][device]), flush=True)
    result["runs_on"] = choose(result["timings"])
    result["works"] = result["runs_on"] is not None
    if result["works"]:
        try:
            worker = Worker(model_id, result["runs_on"])
            for voice in model["voices"]:
                for number, text in enumerate(CONFIG["sentences"], 1):
                    name = f"{voice}-{number}.wav"
                    reply = worker.say(text, voice, f"{folder}/{name}")
                    result["clips"].append({"file": name, "voice": voice, "sentence": number,
                                            "gen_s": reply["gen_s"], "audio_s": reply["audio_s"]})
            worker.close()
        except Exception:
            result["works"] = False
            result["error"] = traceback.format_exc()[-3000:]
    else:
        result["error"] = "\n".join(entry["error"] for entry in result["timings"].values())[-3000:]
    with open(f"{folder}/result.json", "w") as out:
        json.dump(result, out, indent=2)
    print("runs on", result["runs_on"], "works", result["works"], "clips", len(result["clips"]))
    sys.exit(0 if result["works"] else 1)


if __name__ == "__main__":
    run(sys.argv[1])
