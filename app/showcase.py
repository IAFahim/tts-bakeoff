import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import uuid
import wave
from pathlib import Path

from pool import MODELS, Worker, gpu_memory

CONFIG = json.loads(Path(__file__).with_suffix(".json").read_text())
OUTPUT = Path("/lab/out/showcase")


def read_results(model_id):
    path = OUTPUT / model_id / "result.json"
    return json.loads(path.read_text()) if path.exists() else {"id": model_id, "clips": {}}


def save_results(result):
    path = OUTPUT / result["id"] / "result.json"
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


def fish_request(text, voice, path, **options):
    url = os.environ["DRAMA3_URL"] + "/tts"
    prompt = text if text.startswith("<|speaker:") else f"<|speaker:{voice[-1]}|>{text}"
    body = json.dumps({"input": prompt, "n_predict": 1000, "seed": 1, **options}).encode()
    request = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    start = time.perf_counter()
    with urllib.request.urlopen(request, timeout=180) as response:
        path.write_bytes(response.read())
    return {"gen_s": round(time.perf_counter() - start, 3)}


def audio8_request(text, voice, path, ref_audio=None, ref_text=None, **options):
    url = os.environ["AUDIO8_URL"]
    boundary = uuid.uuid4().hex
    fields = {"text": text, "seed": voice.removeprefix("seed-"), **options}
    if ref_audio is not None:
        fields["reference_text"] = ref_text
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode()
             for key, value in fields.items()]
    if ref_audio is not None:
        parts.extend([
            f'--{boundary}\r\nContent-Disposition: form-data; name="reference_audio"; filename="reference.wav"\r\n'
            'Content-Type: audio/wav\r\n\r\n'.encode(),
            Path(ref_audio).read_bytes(), b"\r\n",
        ])
    body = b"".join(parts + [f"--{boundary}--\r\n".encode()])
    request = urllib.request.Request(url + "/api/synthesize", body,
                                     {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.load(response)
    item = result["id"]
    if not re.fullmatch(r"[a-zA-Z0-9-]+", item):
        raise ValueError("unexpected Audio8 output ID")
    output = f"{url}/api/outputs/{item}"
    try:
        with urllib.request.urlopen(output + ".wav", timeout=30) as response:
            path.write_bytes(response.read())
    finally:
        urllib.request.urlopen(urllib.request.Request(output, method="DELETE"), timeout=30).close()
    return {"gen_s": result["elapsed_sec"]}


def inflect_events(text, voice, path, seed=42):
    started = time.perf_counter()
    command = [MODELS["inflect_mini"]["python"], "/lab/models/inflect_mini/run.py", "events",
               "--voice", voice, "--profile", "base", "--seed", str(seed), "--text", text, "--output", str(path)]
    result = subprocess.run(command, check=False, capture_output=True, text=True, timeout=180)
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    return {"gen_s": round(time.perf_counter() - started, 3)}


def clips_for(model_id, spec):
    voices = spec.get("voices") or MODELS[model_id]["voices"]
    for idx, scene in enumerate(CONFIG["scenes"]):
        case = {**scene, "voice": voices[idx % len(voices)]}
        options = spec.get("scene_options", {}).get(scene["id"])
        if options:
            case["options"] = options
        yield case
    yield from spec.get("clips", [])


def render(model_id):
    spec = CONFIG["models"][model_id]
    directory = OUTPUT / model_id
    directory.mkdir(parents=True, exist_ok=True)
    result = read_results(model_id)
    result["device"] = spec["device"]
    pending = []
    for clip in clips_for(model_id, spec):
        saved = result["clips"].get(clip["id"], {})
        if saved.get("input") != clip or not saved.get("file") or not (directory / saved["file"]).is_file():
            pending.append(clip)
    if not pending:
        return
    print(model_id, "starting", len(pending), "clips", flush=True)
    worker = None
    try:
        if model_id == "drama3":
            say = fish_request
        elif model_id == "audio8" and "AUDIO8_URL" in os.environ:
            say = audio8_request
        else:
            worker = Worker(model_id, spec["device"])
            say = worker.say
            result["load_s"] = worker.ready["load_s"]
        for clip in pending:
            name = clip["id"]
            path = directory / f"{name}.wav"
            temp = path.with_suffix(".tmp.wav")
            entry = {"input": clip}
            try:
                render_clip = inflect_events if clip.get("runner") == "inflect_events" else say
                reply = render_clip(clip["text"], clip["voice"], temp, **clip.get("options", {}))
                with wave.open(str(temp), "rb") as audio:
                    count = audio.getnframes()
                    if not count or not any(audio.readframes(count)):
                        raise ValueError("empty or silent WAV")
                    entry.update(audio_s=round(count / audio.getframerate(), 3), sample_rate=audio.getframerate())
                entry["gen_s"] = reply["gen_s"]
                memory = gpu_memory() if spec["device"] == "cuda" and render_clip != inflect_events else None
                if memory is not None:
                    entry["vram_mib"] = memory[0]
                temp.replace(path)
                entry["file"] = path.name
                print(model_id, name, entry["gen_s"], entry["audio_s"], flush=True)
            except Exception as error:
                temp.unlink(missing_ok=True)
                entry["error"] = str(error)[-600:]
                print(model_id, name, entry["error"], flush=True)
            result["clips"][name] = entry
            save_results(result)
    finally:
        if worker is not None:
            worker.close()


def check_models(model_ids):
    from heard import Transcriber, audio

    transcribe = Transcriber()
    listener = Worker("emotion2vec", "cuda")
    try:
        for model_id in model_ids:
            result = read_results(model_id)
            for clip in result["clips"].values():
                if "file" not in clip or "check" in clip:
                    continue
                path = OUTPUT / model_id / clip["file"]
                source = clip["input"]
                waveform = audio(str(path))
                language = source.get("language", "en")
                if language == "en":
                    expected = re.sub(r"\[[^\]]*\]|<[^>]*>", " ", source["text"])
                    transcript = transcribe.check_english(waveform, source.get("expected", expected))
                else:
                    transcript = {"text": transcribe(waveform, language), "language": language}
                heard = listener.say(str(path), "", "/tmp/showcase-listener-unused", include_scores=True)
                clip["check"] = {"whisper": transcript, "emotion2vec": heard["scores"],
                                 "rms": round(float((waveform ** 2).mean() ** 0.5), 4)}
                save_results(result)
            print(model_id, "checked", sum("check" in c for c in result["clips"].values()), "clips", flush=True)
    finally:
        listener.close()


def main():
    args = sys.argv[1:]
    if args[:1] == ["--check"]:
        check_models(args[1:] or CONFIG["models"])
        return
    failed = []
    for model_id in args or CONFIG["models"]:
        try:
            render(model_id)
            if any("error" in clip for clip in read_results(model_id)["clips"].values()):
                failed.append(model_id)
        except Exception as error:
            print(model_id, "failed:", error, flush=True)
            failed.append(model_id)
    if failed:
        sys.exit(f"Retry failed models: {', '.join(failed)}")


if __name__ == "__main__":
    main()
