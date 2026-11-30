import json
import os
import statistics
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor

from pool import CONFIG, MODELS, Worker, gpu_memory

CORES = 6
ROUNDS = 3
LEVELS = (1, 2, 4, 8, 16, 32)
LIVE_LEVELS = (1, 2, 4)
ALWAYS_TRY = 8
KEEP_FREE_VRAM_MB = 1500
RAM_LIMIT_MB = 10000


def level(model, device, count, folder):
    text = model.get("bench_input") or CONFIG["sentences"][0]
    voice = (model.get("voices") or [""])[0]
    before = gpu_memory()
    workers = []
    try:
        for number in range(count):
            worker = Worker(model["id"], device, max(1, CORES // count))
            workers.append(worker)
            worker.say(text, voice, f"{folder}/warm-{number}.wav")
        start = threading.Barrier(count + 1)

        def hammer(number):
            start.wait()
            waits, spoken = [], 0.0
            for _ in range(ROUNDS):
                asked = time.perf_counter()
                reply = workers[number].say(text, voice, f"{folder}/bench-{number}.wav")
                waits.append(time.perf_counter() - asked)
                spoken += reply["audio_s"]
            return waits, spoken, reply["ram_mb"]

        with ThreadPoolExecutor(count) as pool:
            jobs = [pool.submit(hammer, number) for number in range(count)]
            start.wait()
            began = time.perf_counter()
            done = [job.result() for job in jobs]
            wall = time.perf_counter() - began
        after = gpu_memory()
        waits = [wait for entry in done for wait in entry[0]]
        live = model.get("live_service")
        return {"at_once": count, "speech_s_per_s": round(sum(entry[1] for entry in done) / wall, 2),
                "wait_median_s": round(statistics.median(waits), 3), "wait_worst_s": round(max(waits), 3),
                "audio_s": round(done[0][1] / ROUNDS, 2),
                "vram_mb": after[0] - before[0] if device == "cuda" and before and after and not live else None,
                "vram_free_mb": after[1] if after else None,
                "ram_mb": None if live else sum(entry[2] for entry in done)}
    finally:
        for worker in workers:
            worker.close()


def device_bench(model, device, folder):
    rows, stopped = [], "reached the highest level tried"
    for count in LIVE_LEVELS if model.get("live_service") else LEVELS:
        try:
            row = level(model, device, count, folder)
        except Exception:
            stopped = f"{count} at once failed: " + traceback.format_exc().strip().splitlines()[-1][-300:]
            break
        rows.append(row)
        print(device, json.dumps(row), flush=True)
        if count >= ALWAYS_TRY and row["speech_s_per_s"] < rows[-2]["speech_s_per_s"] * 1.1:
            stopped = "more at once stopped adding speed"
            break
        if row["vram_mb"] and row["vram_free_mb"] - row["vram_mb"] < KEEP_FREE_VRAM_MB:
            stopped = "next step would not fit in VRAM beside audio8"
            break
        if row["ram_mb"] and row["ram_mb"] * 2 > RAM_LIMIT_MB:
            stopped = "next step would pass the lab's 12 GB RAM limit"
            break
    return {"rows": rows, "stopped": stopped}


def run(model_id):
    model = MODELS[model_id]
    folder = f"/lab/out/bench/{model_id}"
    os.makedirs(folder, exist_ok=True)
    path = f"/lab/out/samples/{model_id}/result.json"
    with open(path) as saved:
        timings = json.load(saved)["timings"]
    report = {"ci_job_running": os.environ.get("CI_BUSY", "0") != "0", "cores": CORES, "devices": {}}
    for device, entry in timings.items():
        if entry["works"]:
            report["devices"][device] = device_bench(model, device, folder)
    for name in os.listdir(folder):
        os.remove(f"{folder}/{name}")
    with open(f"/lab/out/samples/{model_id}/bench.json", "w") as out:
        json.dump(report, out, indent=2)
    print(json.dumps({device: entry["stopped"] for device, entry in report["devices"].items()}))


run(sys.argv[1])
