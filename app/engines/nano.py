import sys

import torch
from safetensors.torch import load_file

from . import wav_bytes

ROOT = "/lab/models/nano"
sys.path.insert(0, ROOT)


def load():
    import nano_tts

    torch.set_num_threads(4)
    model = nano_tts.load(folder=ROOT, weights="nano-tts.safetensors")
    packs = load_file(f"{ROOT}/voices.safetensors")

    def synth(text, voice):
        model._voices[voice] = packs[voice]
        return wav_bytes(model(text, voice=voice), 24000)

    return synth
