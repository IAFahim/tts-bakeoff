import json
import os
import sys
import traceback

from pool import CONFIG, MODELS, Worker
from sample import choose, measure, weights_mb


def run(model_id):
    model = MODELS[model_id]
    folder = f"/lab/out/samples/{model_id}"
    os.makedirs(folder, exist_ok=True)
    result = {"id": model_id, "ci_job_running": os.environ.get("CI_BUSY", "0") != "0",
              "weights_mb": weights_mb(model_id), "timings": {}, "heard": {}}
    for device in model["devices"]:
        try:
            result["timings"][device] = measure(model, device, f"{folder}/probe.wav", model["bench_input"], "")
        except Exception:
            result["timings"][device] = {"works": False, "error": traceback.format_exc()[-3000:]}
        print(device, json.dumps(result["timings"][device]), flush=True)
    result["runs_on"] = choose(result["timings"])
    result["works"] = result["runs_on"] is not None
    if result["works"]:
        worker = Worker(model_id, result["runs_on"])
        ear = lambda path: {key: worker.say(path, "", "/tmp/unused")[key] for key in ("emotion", "score")}
        result["its_own_example"] = ear(f"/lab/models/{model_id}/example/test.wav")
        for entry in CONFIG["models"]:
            try:
                with open(f"/lab/out/samples/{entry['id']}/result.json") as saved:
                    clips = json.load(saved)["clips"]
            except OSError:
                continue
            result["heard"][entry["id"]] = {clip["file"]: ear(f"/lab/out/samples/{entry['id']}/{clip['file']}") for clip in clips}
            print(entry["id"], [item["emotion"] for item in result["heard"][entry["id"]].values()], flush=True)
        worker.close()
    else:
        result["error"] = "\n".join(entry["error"] for entry in result["timings"].values())[-3000:]
    with open(f"{folder}/result.json", "w") as out:
        json.dump(result, out, indent=2)
    print("runs on", result["runs_on"], "works", result["works"])
    sys.exit(0 if result["works"] else 1)


run(sys.argv[1])
