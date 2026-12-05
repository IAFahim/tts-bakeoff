from . import DEVICE, THREADS, wav_bytes


def load():
    from libra_tts import LibraTTS

    tts = LibraTTS(
        model="/lab/models/libra",
        backend="cuda" if DEVICE == "cuda" else "onnx",
        threads=THREADS,
        compile=False,
    )

    def synth(text, voice, lang="en", style=None, pace=None):
        audio = tts.synthesize(text, voice=voice, lang=lang, style=style, pace=pace, seed=0)
        return wav_bytes(audio, tts.sample_rate)

    return synth
