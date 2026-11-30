import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "app/models.json").read_text())
NAMES = {"cuda": "GPU", "cpu": "CPU"}


def load(model_id, name):
    path = ROOT / "samples" / model_id / name
    return json.loads(path.read_text()) if path.exists() else None


def took(entry):
    if entry is None:
        return "no"
    return f"{entry['gen_s']} s" if entry["works"] else "failed"


def footprint(data):
    entry = data["timings"][data["runs_on"]]
    if data["runs_on"] == "cuda":
        return f"{entry['vram_mb']} MB VRAM" if entry["vram_mb"] else "in the running service"
    return f"{entry['ram_mb']} MB RAM"


def error_line(text):
    return text.strip().splitlines()[-1][:140].replace("|", "/")


rows, load_rows, listen, failures = [], [], [], []
for model in CONFIG["models"]:
    name = f"[{model['title']}](https://huggingface.co/{model['repo']})"
    data = load(model["id"], "result.json")
    bench = load(model["id"], "bench.json")
    if model.get("skipped"):
        rows.append(f"| {name} | skipped: {model['skipped']} | | | | | | | {model['license']} |")
        continue
    if data is None:
        rows.append(f"| {name} | not run yet | | | | | | | {model['license']} |")
        continue
    for device, entry in data["timings"].items():
        if not entry["works"]:
            failures.append(f"- {model['title']} on {NAMES[device]}: {error_line(entry['error'])}")
    if not data["works"]:
        rows.append(f"| {name} | does not work | | | | | | | {model['license']} |")
        continue
    chosen = data["timings"][data["runs_on"]]
    size = f"{data['weights_mb']} MB" if data.get("weights_mb") else "already installed"
    busy = " (CI job was running)" if data.get("ci_job_running") else ""
    rows.append(f"| {name} | works{busy} | {NAMES[data['runs_on']]} | {took(data['timings'].get('cuda'))} | {took(data['timings'].get('cpu'))} "
                f"| {chosen['audio_s']} s | {footprint(data)}, loads in {chosen['load_s']} s | {size} | {model['license']} |")
    for device, entry in (bench or {}).get("devices", {}).items():
        if entry["rows"]:
            top = max(row["speech_s_per_s"] for row in entry["rows"])
            best = next(row for row in entry["rows"] if row["speech_s_per_s"] >= top * 0.9)
            memory = f"{best['vram_mb']} MB VRAM" if best["vram_mb"] else f"{best['ram_mb']} MB RAM" if best["ram_mb"] else "service"
            steps = ", ".join(f"{row['at_once']}: {row['speech_s_per_s']}x" for row in entry["rows"])
            load_rows.append(f"| {model['title']} | {NAMES[device]} | {best['at_once']} | {best['speech_s_per_s']}x | {best['wait_median_s']} s / {best['wait_worst_s']} s "
                             f"| {memory} | {steps} | {entry['stopped']} |")
    listen.append(f"\n### {model['title']}\n\n| Voice | " + " | ".join(f"Sentence {n}" for n in range(1, 5)) + " |\n|---|---|---|---|---|")
    for voice in model["voices"]:
        cells = [f"[play](samples/{model['id']}/{clip['file']})" for clip in data["clips"] if clip["voice"] == voice]
        listen.append(f"| {voice} | " + " | ".join(cells) + " |")

sentences = "\n".join(f"{number}. {text}" for number, text in enumerate(CONFIG["sentences"], 1))
newline = "\n"
(ROOT / "README.md").write_text(f"""# TTS bake-off

The same four sentences spoken by each small text-to-speech model, on one Linux box with an RTX 3060 12 GB.
Nobody has judged the sound yet: listen and decide.

## Sentences

{sentences}

## Speed, one request at a time

Time is the best of three warm runs of sentence 1. CPU uses 4 threads. A model runs on the GPU only if the GPU is at least 20% faster than the CPU.

| Model | Status | Runs on | GPU time | CPU time | Speech made | Memory | Weights | License |
|---|---|---|---|---|---|---|---|---|
{newline.join(rows)}

## Many requests at once

N copies of the model each make sentence 1 three times, all at the same moment. On CPU each copy gets 6/N threads.
"Best N" is the fewest copies that reach 90% of the top total speed.
"Speech per second" is seconds of speech made per second of waiting: 20x keeps up with about 20 listeners.
Everything ran inside a limit of 6 of the box's 12 CPU threads, with the existing audio8 service holding about 1.3 GB of VRAM.

| Model | On | Best N | Speech per second | Wait, middle / worst | Memory at best | All steps | Why it stopped |
|---|---|---|---|---|---|---|---|
{newline.join(load_rows)}

## Failures

{newline.join(failures) or "None."}

## Listen
{newline.join(listen)}

## Live page

Put `TTS_BOX=user@host` in `.env`, then run `./tts`. It opens http://localhost:8997 through an SSH tunnel. `./tts off` stops it.

## On the box

Everything lives in `~/tts-lab`. `app/lab.sh build`, `fetch ID`, `env ID`, `sample ID`, `bench ID`, `up`, `down`.
Models run in Docker with no network. To remove all of it: `app/lab.sh down`, `docker rmi tts-lab:1`, `rm -rf ~/tts-lab`.
""")
