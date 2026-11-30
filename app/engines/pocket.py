import os

import torch

from . import DEVICE, THREADS, wav_bytes

os.environ["HF_HUB_CACHE"] = "/lab/models/pocket/hub"


def load():
    from pocket_tts import TTSModel

    model = TTSModel.load_model(language="english")
    if not model.has_voice_cloning:
        raise RuntimeError("the gated weights were not found")
    torch.set_num_threads(THREADS)
    model.to("cuda" if DEVICE == "cuda" else "cpu")
    states = {}

    def synth(text, voice):
        if voice not in states:
            states[voice] = model.get_state_for_audio_prompt(voice)
        return wav_bytes(model.generate_audio(states[voice], text).detach().cpu().numpy(), model.sample_rate)

    return synth
