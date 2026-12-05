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

    def synth(text, voice, language="en", speed=1.0, seed=None, ref_audio=None, ref_text=None):
        key = (voice, ref_audio, ref_text)
        if key not in voices:
            voices[key] = tts.preset_voice(voice) if ref_audio is None else tts.voice(ref_audio, ref_text, "en")
        return wav_bytes(tts.generate(text, voices[key], language=language, speed=speed, seed=seed), tts.sample_rate)

    return synth
