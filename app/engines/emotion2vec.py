import soundfile
import torch
import torchaudio
from funasr import AutoModel

from . import DEVICE, THREADS

ROOT = "/lab/models/emotion2vec"


def load():
    torch.set_num_threads(THREADS)
    model = AutoModel(model=ROOT, device="cuda:0" if DEVICE == "cuda" else "cpu", ncpu=THREADS, disable_update=True, disable_pbar=True)

    def listen(path, voice, include_scores=False):
        data, rate = soundfile.read(path, dtype="float32", always_2d=True)
        samples = torchaudio.functional.resample(torch.from_numpy(data.mean(axis=1)[: rate * 30]), rate, 16000)
        found = model.generate(input=samples, granularity="utterance", extract_embedding=False)[0]
        scores = {label.split("/")[-1].strip("<>"): round(float(score), 3) for label, score in zip(found["labels"], found["scores"])}
        top = max(scores, key=scores.get)
        result = {"emotion": top, "score": scores[top], "audio_s": round(len(samples) / 16000, 2)}
        if include_scores:
            result["scores"] = scores
        return result

    return listen
