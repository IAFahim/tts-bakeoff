import sys

import torch
from safetensors.torch import load_file

from . import DEVICE, THREADS, wav_bytes

ROOT = "/lab/models/nano"
sys.path.insert(0, ROOT)


def load():
    import nano_tts

    torch.set_num_threads(THREADS)
    model = nano_tts.load(folder=ROOT, weights="nano-tts.safetensors", device=DEVICE)
    packs = load_file(f"{ROOT}/voices.safetensors")

    def synth(text, voice, speed=1.0):
        model._voices[voice] = packs[voice].unsqueeze(1)
        return wav_bytes(model(text, voice=voice, speed=speed), 24000)

    return synth
