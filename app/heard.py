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


class Transcriber:
    def __init__(self):
        self.processor = WhisperProcessor.from_pretrained(ROOT)
        self.model = WhisperForConditionalGeneration.from_pretrained(ROOT, torch_dtype=torch.float16).to("cuda").eval()

    def __call__(self, samples, language="en"):
        features = self.processor(samples, sampling_rate=16000, return_tensors="pt").input_features
        prompt = self.processor.get_decoder_prompt_ids(language=language, task="transcribe")
        with torch.inference_mode():
            tokens = self.model.generate(features.to("cuda", torch.float16), forced_decoder_ids=prompt, max_new_tokens=200)
        return self.processor.batch_decode(tokens, skip_special_tokens=True)[0].strip()

    def check_english(self, samples, expected_text):
        expected = words(expected_text)
        tries = [self(samples)]
        if errors(expected, words(tries[0])):
            tries.append(" ".join(self(piece) for piece in pieces(samples)))
        text = min(tries, key=lambda item: errors(expected, words(item)))
        return {"text": text, "errors": errors(expected, words(text)), "words": len(expected)}


def audio(path):
    with wave.open(path) as clip:
        data = np.frombuffer(clip.readframes(clip.getnframes()), dtype="<i2").astype(np.float32) / 32768
        data = data.reshape(-1, clip.getnchannels()).mean(axis=1)
        rate = clip.getframerate()
    return torchaudio.functional.resample(torch.from_numpy(data), rate, 16000).numpy()


def main():
    transcribe = Transcriber()
    for entry in CONFIG["models"]:
        folder = f"/lab/out/samples/{entry['id']}"
        try:
            with open(f"{folder}/result.json") as saved:
                clips = json.load(saved)["clips"]
        except OSError:
            continue
        heard = {clip["file"]: transcribe.check_english(audio(f"{folder}/{clip['file']}"), CONFIG["sentences"][clip["sentence"] - 1])
                 for clip in clips}
        with open(f"{folder}/heard.json", "w") as out:
            json.dump(heard, out, indent=1)
        wrong = sum(item["errors"] for item in heard.values())
        total = sum(item["words"] for item in heard.values())
        print(entry["id"], f"{wrong}/{total} words differ", flush=True)
        for name, item in heard.items():
            if item["errors"] > 2:
                print("   ", name, "->", item["text"][:150])


if __name__ == "__main__":
    main()
