import ptts

from . import DEVICE, wav_bytes

ROOT = "/lab/models/phonon40"
VOICE_FILES = {"Zoey": "NbpkqMVS3CJeq2j8", "Easton": "LMDIYE0Oa377Qh6Z"}


def load():
    model = ptts.TTS(ROOT, device=DEVICE, lang="en", quant="q8")
    for name, voice_id in VOICE_FILES.items():
        model.add_voice(name, f"{ROOT}/catalog/voices/{voice_id}.safetensors")

    def synth(text, voice, temperature=None, seed=None):
        return wav_bytes(model.synth(text, voice=voice, temperature=temperature, seed=seed), model.sample_rate)

    return synth
