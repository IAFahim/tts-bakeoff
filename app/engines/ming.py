import sys

import torch

from . import wav_bytes

sys.path.insert(0, "/lab/src/ming")


def load():
    from ming_tts import MingTTS

    model = MingTTS("/lab/models/ming", device="cuda:0", text_normalization=False)

    def synth(text, voice):
        torch.manual_seed(1895)
        audio = model.synthesize(task="IP", text=text, language_id="English", controls={"ip": voice}, use_zero_spk_emb=True)
        return wav_bytes(audio.detach().float().cpu().numpy(), model.sample_rate)

    return synth
