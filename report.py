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
        return "not tried"
    return f"{entry['gen_s']} s" if entry["works"] else "failed"


def check(model_id):
    heard = load(model_id, "heard.json")
    if heard is None:
        return "not checked"
    wrong = sum(item["errors"] for item in heard.values())
    total = sum(item["words"] for item in heard.values())
    return f"{total - wrong} of {total}"


def footprint(data):
    entry = data["timings"][data["runs_on"]]
    if data["runs_on"] == "cuda":
        return f"{entry['vram_mb']} MB VRAM" if entry["vram_mb"] else "in the running service"
    return f"{entry['ram_mb']} MB RAM"


def error_line(text):
    return text.strip().splitlines()[-1][:140].replace("|", "/")


def showcase_section():
    showcase = json.loads((ROOT / "app/showcase.json").read_text())
    titles = {model["id"]: model["title"].removesuffix(" (the running service)") for model in CONFIG["models"]}
    titles["drama3"] = "Fish Audio Drama 3"
    scene_count = len(showcase["scenes"])
    lines = [
        "## Expressive showcase\n",
        "Three shared scenes test delight, suspense and urgency through the wording. "
        "The feature demos use each model's available controls, including matched lines for comparing direction and settings. "
        "Each result file records the prompt, voice, settings and measurements. [Exact scene texts](app/showcase.json)\n",
        "Drama 3's whisper had about 3% of the plain take's RMS amplitude on the same words. "
        "[Plain delivery](samples/showcase/drama3/plain.wav) · [Whisper](samples/showcase/drama3/whispers.wav) · "
        "[Three-character scene](samples/showcase/drama3/station-scene.wav)\n",
        "Libra read the same line in 5.04 seconds with the excited preset and fast pace, and 7.92 seconds with the sad preset and slow pace. "
        "[Excited](samples/showcase/libra/excited.wav) · [Sad](samples/showcase/libra/sad.wav)\n",
        "| Model | Recommended starting settings | Delight | Suspense | Urgency | Feature demos and results |",
        "|---|---|---|---|---|---|",
    ]
    for model_id, spec in showcase["models"].items():
        folder = f"samples/showcase/{model_id}"
        results = load(f"showcase/{model_id}", "result.json")
        if results is None:
            continue
        links = []
        for index, clip in enumerate(showcase["scenes"] + spec.get("clips", [])):
            result = results["clips"].get(clip["id"], {})
            if "file" in result:
                label = "play" if index < scene_count else clip["label"]
                link = f"[{label}]({folder}/{result['file']})"
                scores = result.get("check", {}).get("emotion2vec", {})
                if index < scene_count and scores:
                    emotion = max(scores, key=scores.get)
                    if emotion == "unk":
                        emotion = "unknown"
                    link += f" · {emotion}"
                links.append(link)
            else:
                links.append(result.get("status", "Render failed"))
        scenes = " | ".join(links[:scene_count])
        features = " · ".join(links[scene_count:] + [f"[Results]({folder}/result.json)"])
        lines.append(f"| {titles[model_id]} | {NAMES[results['device']]}. {spec['note']} | {scenes} | {features} |")
    lines.extend([
        "\nWhisper small checks the words. Emotion2vec+ large labels the shared scenes and records its scores for every clip. "
        "Listen to judge the delivery and use the classifier labels as a second opinion. "
        "Reference-based demos use the [synthetic Kokoro suspense clip](samples/showcase/kokoro/suspense.wav).\n",
        "<details>",
        "<summary>Reproduce the showcase</summary>\n",
        "On the lab host, use the checked-in app files in `~/tts-lab/app`. Run `./lab.sh showcase kokoro` to generate the synthetic reference first. "
        "Pass model IDs to `./lab.sh showcase` and run `./lab.sh showcase --check` to transcribe and score the saved WAVs. "
        "The runner writes to `~/tts-lab/out/showcase`.\n",
        "Audio8 and Drama 3 use their existing local servers. Set `AUDIO8_URL` or `DRAMA3_URL` to the respective loopback URL on the box "
        "when running those IDs. For Drama 3 the tested server flags and weight hashes are in the [benchmark results](other-models/drama-3.json).\n",
        "</details>\n",
    ])
    return "\n".join(lines)


def drama3_section():
    path = ROOT / "other-models" / "drama-3.json"
    if not path.exists():
        return ""
    data = json.loads(path.read_text())
    samples = data["published_samples"]
    published = data["runs"][samples["run"]]["generation"]
    size_gb = sum(item["bytes"] for item in data["weights"]["files"].values()) / 1e9
    out = [
        "\n## Fish Audio Drama 3\n",
        "This standalone run used llama.cpp on the RTX 3060 12 GB and Ryzen 5 8500G. "
        f"The Q4_K_M backbone and BF16 audio projector total {size_gb:.2f} GB on disk. "
        "The server used a 4,096-token context, six CPU threads, and CPU MoE offload. "
        f"[GGUF weights](https://huggingface.co/{data['weights']['repo']})\n",
        "| GPU expert cache | Server ready | Best warm sentence 1 | Speech per second across 8 clips | Highest sampled VRAM | Words heard |",
        "|---|---|---|---|---|---|",
    ]
    for run in data["runs"].values():
        metrics = run["generation"]
        clips = metrics["clips"]
        rate = sum(clip["audio_s"] for clip in clips) / sum(clip["gen_s"] for clip in clips)
        requests = clips + metrics["warm_s1_runs"] + [metrics["first_s1"], metrics["multi_speaker_tags"]]
        vram_mib = max(int(request["vram"].split()[0]) for request in requests)
        heard = run["transcription"]
        out.append(
            f"| {run['moe_cache_mib']:,} MiB | {run['server_ready_ms'] / 1000:.2f} s "
            f"| {metrics['warm_s1_best']['gen_s']:.3f} s | {rate:.2f}x | {vram_mib:,} MiB "
            f"| {heard['correct']} of {heard['total']} |"
        )
    out.extend([
        "\nWord counts use normalized Whisper small transcripts, with a retry at pauses for clips with mismatches. "
        "The voice-cloning request returned HTTP 400 because this GGUF build lacks a voice encoder. "
        f"[Raw results](other-models/drama-3.json) · [Model card]({data['model_card']}) · [Model license]({data['license_url']})\n",
        "The 44.1 kHz mono samples below use `--moe-cache-mib 0`.\n",
        "| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |",
        "|---|---|---|---|---|",
    ])
    for voice in dict.fromkeys(clip["voice"] for clip in published["clips"]):
        cells = [f"[play]({samples['directory']}/{clip['file']})" for clip in published["clips"] if clip["voice"] == voice]
        out.append(f"| {voice} | " + " | ".join(cells) + " |")
    out.append(f"\n[Play the two-speaker dialogue with sigh and laugh tags]({samples['directory']}/{samples['dialogue']})\n")
    return "\n".join(out)


def velvetvoice_section():
    path = ROOT / "other-models" / "velvetvoice.json"
    if not path.exists():
        return ""
    data = json.loads(path.read_text())
    lines = [
        "\n## VelvetVoice\n",
        f"VelvetVoice by {data['author']} uses CC BY 4.0 model weights and Apache-2.0 code. [Source and license]({data['source']})\n",
        f"{data['recommendation']} [Model card]({data['model_card']}) · [Raw results](other-models/velvetvoice.json)\n",
        "Warm timing is the median of three batch-one runs of sentence 1. Streaming is measured separately at 24 kHz. "
        "Peak GPU memory is PyTorch reserved memory during the full run, including batches of up to eight.\n",
        "| Bundle | Device | Output | Warm time | Speech per second | First stream chunk | Peak GPU memory | Word edits across 8 clips |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for config in data["configurations"]:
        checks = [clip["check"]["whisper"] for clip in config["clips"]]
        edits = sum(check["errors"] for check in checks)
        words = sum(check["words"] for check in checks)
        vram = f"{config['peak_vram_mib']:,} MiB" if "peak_vram_mib" in config else "—"
        lines.append(
            f"| {config['bundle'].title()} | {NAMES[config['device']]} | {config['sample_rate'] // 1000} kHz "
            f"| {config['warm_median_s']:.4f} s | {config['rtfx']:.2f}x "
            f"| {config['stream']['first_chunk_s'] * 1000:.0f} ms | {vram} | {edits} / {words} |"
        )
    lines.append("\nThe three voice-design takes use identical text. The math demo's word count includes differences in how Whisper formats numerals.\n")
    lines.append("| Demo | Play | Whisper word edits | Emotion2vec label |")
    lines.append("|---|---|---|---|")
    for clip in data["showcase"]["clips"].values():
        check = clip["check"]
        score = check["emotion2vec"]
        emotion = max(score, key=score.get).replace("unk", "unknown")
        label = clip["input"]["label"]
        path = f"samples/velvetvoice/{clip['file']}"
        lines.append(f"| {label} | [play]({path}) | {check['whisper']['errors']} | {emotion} |")
    lines.append("")
    return "\n".join(lines)


def other_models_section():
    summary_path = ROOT / "other-models" / "summary.json"
    if not summary_path.exists():
        return ""
    summary = json.loads(summary_path.read_text())
    groups = [
        ("llms", "LLMs"),
        ("vlms", "Vision-language models"),
        ("stt", "Speech-to-Text (STT / ASR)"),
        ("embeddings", "Embeddings"),
        ("duplex", "Full-Duplex Audio Control"),
    ]
    out = ["\n## Other models on the same box\n\nBenchmarked standalone on the same RTX 3060 12 GB + Ryzen 5 8500G machine (no servers left running).\n"]
    for key, heading in groups:
        entries = summary.get(key) or []
        if not entries:
            continue
        out.append(f"### {heading}\n")
        if key == "vlms" and summary.get("vlms_note"):
            out.append(summary["vlms_note"] + "\n")
        out.append("| Model | Scope / Config | Speed | Memory | Quality / Notes | License | Raw data |")
        out.append("|---|---|---|---|---|---|---|")
        for item in entries:
            link = f"[{item['name']}](https://huggingface.co/{item['repo']})"
            data_link = f"[json]({item['file']})"
            out.append(
                f"| {link} | {item['quant_or_scope']} | {item['speed']} | {item['memory']} "
                f"| {item['quality']} | {item['license']} | {data_link} |"
            )
        out.append("")
    return "\n".join(out)


rows, load_rows, listen, failures = [], [], [], []
for model in CONFIG["models"]:
    name = f"[{model['title']}](https://huggingface.co/{model['repo']})"
    data = load(model["id"], "result.json")
    bench = load(model["id"], "bench.json")
    if model.get("skipped"):
        rows.append(f"| {name} | skipped: {model['skipped']} | | | | | | | {model['license']} | |")
        continue
    if data is None:
        rows.append(f"| {name} | not run yet | | | | | | | {model['license']} | |")
        continue
    for device, entry in data["timings"].items():
        if not entry["works"]:
            failures.append(f"- {model['title']} on {NAMES[device]}: {error_line(entry['error'])}")
    if not data["works"]:
        rows.append(f"| {name} | does not work | | | | | | | {model['license']} | |")
        continue
    chosen = data["timings"][data["runs_on"]]
    size = f"{data['weights_mb']} MB" if data.get("weights_mb") else "already installed"
    busy = " (CI job was running)" if data.get("ci_job_running") else ""
    load_time = "already running" if model.get("live_service") else f"loads in {chosen['load_s']} s"
    memory_used = "about 1.2 GB VRAM" if model.get("live_service") else footprint(data)
    rows.append(f"| {name} | works{busy} | {NAMES[data['runs_on']]} | {took(data['timings'].get('cuda'))} | {took(data['timings'].get('cpu'))} "
                f"| {chosen['audio_s']} s | {memory_used}, {load_time} | {size} | {model['license']} | {check(model['id'])} |")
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

emotion_text = ""
for listener in CONFIG["listeners"]:
    data = load(listener["id"], "result.json")
    if data is None:
        continue
    name = f"[{listener['title']}](https://huggingface.co/{listener['repo']})"
    emotion_text += f"\n## Emotion listener\n\n{name} does not speak. It hears a clip and names an emotion. Same model as {listener['also']}. License: {listener['license']}.\n"
    if not data["works"]:
        emotion_text += f"\nDoes not work: {error_line(data['error'])}\n"
        continue
    chosen = data["timings"][data["runs_on"]]
    emotion_text += (f"\nRuns on {NAMES[data['runs_on']]}. Time to hear a {chosen['audio_s']} s clip: GPU {took(data['timings'].get('cuda'))}, CPU {took(data['timings'].get('cpu'))}. "
                     f"Memory: {footprint(data)}. Loads in {chosen['load_s']} s. Weights: {data['weights_mb']} MB.\n"
                     f"On its own example file it says: {data['its_own_example']['emotion']}.\n")
    for device, entry in (load(listener["id"], "bench.json") or {}).get("devices", {}).items():
        steps = ", ".join(f"{row['at_once']}: {row['speech_s_per_s']}x" for row in entry["rows"])
        emotion_text += f"\nMany at once on {NAMES[device]} (seconds of audio heard per second): {steps}. Stopped: {entry['stopped']}.\n"
    emotion_text += "\nWhat it heard in each clip. Its guess about synthetic voices is not a quality score.\n\n| Clip | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |\n|---|---|---|---|---|\n"
    for model in CONFIG["models"]:
        for voice in model["voices"]:
            clips = data["heard"].get(model["id"], {})
            cells = [clips.get(f"{voice}-{number}.wav") for number in range(1, 5)]
            if all(cells):
                emotion_text += f"| {model['title']}, {voice} | " + " | ".join(f"{cell['emotion']} {round(cell['score'] * 100)}%" for cell in cells) + " |\n"

sentences = "\n".join(f"{number}. {text}" for number, text in enumerate(CONFIG["sentences"], 1))
newline = "\n"
(ROOT / "README.md").write_text(f"""# TTS bake-off

Text-to-speech models compared on one Linux box with an RTX 3060 12 GB. Listen to the expressive demos and the four shared benchmark sentences.
Phonon 40M and Reverb-TTS are for non-commercial use only (CC-BY-NC-4.0), including their samples.
Pocket TTS may not be used to copy or fake a real person's voice without consent, or to deceive.
Fish Audio S2 Pro is for research and non-commercial use only (Fish Audio Research License).
Audio8 "Realistic 0.6b" now redirects to "Realistic Air", the version used by the lab service.

{showcase_section()}
## Sentences

{sentences}

## Speed, one request at a time

Time is the best of three warm runs of sentence 1. CPU uses 4 threads. A model runs on the GPU only if the GPU is at least 20% faster than the CPU.
The first request after a model loads is slower than these warm times. Each run waited for the CI runner to be idle before starting.
"Words heard" is a rough check by Whisper small that the words are in the 8 clips. It says nothing about how nice a voice sounds. A clip that came out short on the first pass is checked again, cut at its pauses.

| Model | Status | Runs on | GPU time | CPU time | Speech made | Memory | Weights | License | Words heard |
|---|---|---|---|---|---|---|---|---|---|
{newline.join(rows)}

## Many requests at once

N copies of the model each make sentence 1 three times, all at the same moment. On CPU each copy gets 6/N threads.
"Best N" is the fewest copies that reach 90% of the top total speed.
"Speech per second" is seconds of speech made per second of waiting: 20x keeps up with about 20 listeners.
Everything ran inside a limit of 6 of the box's 12 CPU threads, with the existing audio8 service holding about 1.3 GB of VRAM.

| Model | On | Best N | Speech per second | Wait, middle / worst | Memory at best | All steps | Why it stopped |
|---|---|---|---|---|---|---|---|
{newline.join(load_rows)}
{drama3_section()}
{velvetvoice_section()}
{emotion_text}
## Failures

{newline.join(failures) or "None."}

## Listen
{newline.join(listen)}
{other_models_section()}
## Live page

Put `TTS_BOX=user@host` in `.env`, then run `./tts`. It opens http://localhost:8997 through an SSH tunnel. `./tts off` stops it.
Nothing starts by itself: no model runs on the box until you ask, and nothing comes back after a reboot.
Audio8 is a separate service and is off by default, so its button works only while you have started it.

## On the box

Everything lives in `~/tts-lab`. `app/lab.sh build`, `fetch ID`, `env ID`, `sample ID`, `bench ID`, `up`, `down`.
Models run in Docker with no network. To remove all of it: `app/lab.sh down`, `docker rmi tts-lab:1`, `rm -rf ~/tts-lab`.
""")
