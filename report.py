import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "app/models.json").read_text())


def result(model_id):
    path = ROOT / "samples" / model_id / "result.json"
    return json.loads(path.read_text()) if path.exists() else None


def memory(data):
    if data.get("device") == "GPU":
        used = data.get("vram_mb")
        return f"{used} MB VRAM" if used else "GPU (running service)"
    return f"CPU only, {data.get('ram_mb')} MB RAM"


rows, listen = [], []
for model in CONFIG["models"]:
    name = f"[{model['title']}](https://huggingface.co/{model['repo']})"
    data = result(model["id"])
    if model.get("skipped"):
        rows.append(f"| {name} | skipped: {model['skipped']} | | | | | {model['license']} |")
    elif data is None:
        rows.append(f"| {name} | not run yet | | | | | {model['license']} |")
    elif not data["works"]:
        last = data["error"].strip().splitlines()[-1][:120].replace("|", "/")
        rows.append(f"| {name} | does not work: {last} | | | | | {model['license']} |")
    else:
        size = f"{data['weights_mb']} MB" if data.get("weights_mb") else "already installed"
        busy = " (CI job was running)" if data.get("ci_job_running") else ""
        rows.append(f"| {name} | works | {memory(data)} | {data['load_s']} s | {data['gen_s']} s for {data['audio_s']} s of speech{busy} | {size} | {model['license']} |")
        listen.append(f"\n### {model['title']}\n\n| Voice | " + " | ".join(f"Sentence {n}" for n in range(1, 5)) + " |\n|---|---|---|---|---|")
        for voice in model["voices"]:
            cells = [f"[play](samples/{model['id']}/{clip['file']})" for clip in data["clips"] if clip["voice"] == voice]
            listen.append(f"| {voice} | " + " | ".join(cells) + " |")

sentences = "\n".join(f"{number}. {text}" for number, text in enumerate(CONFIG["sentences"], 1))
(ROOT / "README.md").write_text(f"""# TTS bake-off

The same four sentences spoken by each small text-to-speech model, on one Linux box with an RTX 3060 12 GB.
Nobody has judged the sound yet: listen and decide.

## Sentences

{sentences}

## Results

Time is the best of three warm runs of sentence 1. Load is the time to start the model. CPU models use 4 threads, inside a 6-core container.

| Model | Status | Memory | Load | Time | Weights | License |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

## Listen
{chr(10).join(listen)}

## Live page

Put `TTS_BOX=user@host` in `.env`, then run `./tts`. It opens http://localhost:8997 through an SSH tunnel. `./tts off` stops it.

## On the box

Everything lives in `~/tts-lab`. `app/lab.sh build`, `fetch ID`, `env ID`, `sample ID`, `up`, `down`.
Models run in Docker with no network. To remove all of it: `app/lab.sh down`, `docker rmi tts-lab:1`, `rm -rf ~/tts-lab`.
""")
