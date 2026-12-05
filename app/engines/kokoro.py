import torch
from kokoro import KModel, KPipeline

from . import DEVICE, THREADS, wav_bytes

ROOT = "/lab/models/kokoro"
REPO = "hexgrad/Kokoro-82M"


def load():
    model = KModel(repo_id=REPO, config=f"{ROOT}/config.json", model=f"{ROOT}/kokoro-v1_0.pth").to(DEVICE).eval()
    torch.set_num_threads(THREADS)
    pipes = {}

    def synth(text, voice, speed=1.0):
        lang = voice[0]
        if lang not in pipes:
            pipes[lang] = KPipeline(lang_code=lang, repo_id=REPO, model=model)
        parts = [result.audio for result in pipes[lang](text, voice=f"{ROOT}/voices/{voice}.pt", speed=speed)]
        return wav_bytes(torch.cat(parts).cpu().numpy(), 24000)

    return synth
