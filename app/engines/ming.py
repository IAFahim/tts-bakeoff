import sys

import torch

from . import DEVICE, THREADS, wav_bytes

sys.path.insert(0, "/lab/src/ming")


def load():
    from ming_tts import MingTTS

    torch.set_num_threads(THREADS)
    model = MingTTS("/lab/models/ming", device="cuda:0" if DEVICE == "cuda" else "cpu", text_normalization=False)

    def synth(text, voice, task="IP", language_id="English", instruction=None, controls=None, max_decode_steps=1000):
        torch.manual_seed(1895)
        if task == "IP":
            controls = {"ip": voice}
        with torch.autocast("cpu", dtype=torch.bfloat16, enabled=DEVICE == "cpu"):
            audio = model.synthesize(task=task, text=text, language_id=language_id, instruction=instruction,
                                     controls=controls, use_zero_spk_emb=True, max_decode_steps=max_decode_steps)
        return wav_bytes(audio.detach().float().cpu().numpy(), model.sample_rate)

    return synth
