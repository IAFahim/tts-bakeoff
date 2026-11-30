import sys

import torch

from . import DEVICE, THREADS, wav_bytes

sys.path.insert(0, "/lab/src/ming")


def load():
    from ming_tts import MingTTS

    torch.set_num_threads(THREADS)
    model = MingTTS("/lab/models/ming", device="cuda:0" if DEVICE == "cuda" else "cpu", text_normalization=False)

    def synth(text, voice):
        torch.manual_seed(1895)
        with torch.autocast("cpu", dtype=torch.bfloat16, enabled=DEVICE == "cpu"):
            audio = model.synthesize(task="IP", text=text, language_id="English", controls={"ip": voice}, use_zero_spk_emb=True)
        return wav_bytes(audio.detach().float().cpu().numpy(), model.sample_rate)

    return synth
