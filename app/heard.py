import json
import re
import wave

import numpy as np
import torch
import torchaudio
from transformers import WhisperForConditionalGeneration, WhisperProcessor

CONFIG = json.load(open("/lab/app/models.json"))
ROOT = "/lab/models/whisper_check"


def words(text):
    text = text.lower().replace("p.m.", "pm").replace("a.m.", "am")
    text = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", text)
    return re.findall(r"[a-z]+|\d+", text.replace("'", ""))


def errors(expected, heard):
    row = list(range(len(heard) + 1))
    for i, want in enumerate(expected, 1):
        previous, row[0] = row[0], i
        for j, got in enumerate(heard, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (want != got))
    return row[-1]


def pieces(samples, rate=16000):
    step = rate // 10
    quiet = [float(np.abs(samples[i:i + step]).max()) < 0.01 for i in range(0, len(samples), step)]
    cuts, run = [0], 0
    for index, silent in enumerate(quiet + [False]):
        if silent:
            run += 1
            continue
        if run >= 3 and index < len(quiet) and (index - run // 2) * step - cuts[-1] >= rate:
            cuts.append((index - run // 2) * step)
        run = 0
    return [samples[a:b] for a, b in zip(cuts, cuts[1:] + [len(samples)])]


def transcribe(samples):
    features = processor(samples, sampling_rate=16000, return_tensors="pt").input_features
    with torch.inference_mode():
        tokens = model.generate(features.to("cuda", torch.float16), forced_decoder_ids=processor.get_decoder_prompt_ids(language="en", task="transcribe"), max_new_tokens=200)
    return processor.batch_decode(tokens, skip_special_tokens=True)[0].strip()


def audio(path):
    with wave.open(path) as clip:
        data = np.frombuffer(clip.readframes(clip.getnframes()), dtype="<i2").astype(np.float32) / 32768
        data = data.reshape(-1, clip.getnchannels()).mean(axis=1)
        rate = clip.getframerate()
    return torchaudio.functional.resample(torch.from_numpy(data), rate, 16000).numpy()


processor = WhisperProcessor.from_pretrained(ROOT)
model = WhisperForConditionalGeneration.from_pretrained(ROOT, torch_dtype=torch.float16).to("cuda").eval()

for entry in CONFIG["models"]:
    folder = f"/lab/out/samples/{entry['id']}"
    try:
        with open(f"{folder}/result.json") as saved:
            clips = json.load(saved)["clips"]
    except OSError:
        continue
    heard = {}
    for clip in clips:
        samples = audio(f"{folder}/{clip['file']}")
        expected = words(CONFIG["sentences"][clip["sentence"] - 1])
        tries = [transcribe(samples)]
        if errors(expected, words(tries[0])):
            tries.append(" ".join(transcribe(piece) for piece in pieces(samples)))
        text = min(tries, key=lambda item: errors(expected, words(item)))
        heard[clip["file"]] = {"text": text, "errors": errors(expected, words(text)), "words": len(expected)}
    with open(f"{folder}/heard.json", "w") as out:
        json.dump(heard, out, indent=1)
    wrong = sum(item["errors"] for item in heard.values())
    total = sum(item["words"] for item in heard.values())
    print(entry["id"], f"{wrong}/{total} words differ", flush=True)
    for name, item in heard.items():
        if item["errors"] > 2:
            print("   ", name, "->", item["text"][:150])
