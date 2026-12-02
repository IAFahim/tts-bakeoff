import glob
import os

import torch

from . import DEVICE, THREADS, wav_bytes

os.environ["HF_HUB_CACHE"] = "/lab/models/reverb/hub"


def load():
    from reverb_tts import TTS

    release = glob.glob("/lab/models/reverb/hub/models--software-mansion--Reverb-TTS/snapshots/*")[0]
    torch.set_num_threads(THREADS)
    tts = TTS.from_pretrained(release, variant="fp32", device="cuda" if DEVICE == "cuda" else "cpu")
    voices = {}

    def synth(text, voice):
        if voice not in voices:
            voices[voice] = tts.preset_voice(voice)
        return wav_bytes(tts.generate(text, voices[voice], language="en"), tts.sample_rate)

    return synth
