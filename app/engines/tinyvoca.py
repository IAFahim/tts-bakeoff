import os
import re

import numpy as np
import onnxruntime as ort

from . import DEVICE, THREADS, wav_bytes

ROOT = "/lab/models/tinyvoca"
os.environ["DIZIONE_DATA"] = f"{ROOT}/phonemizer"
VOICE_IDS = {"F2": 0, "M2": 1}


def load():
    import dizione

    options = ort.SessionOptions()
    options.intra_op_num_threads = THREADS
    provider = "CUDAExecutionProvider" if DEVICE == "cuda" else "CPUExecutionProvider"
    if DEVICE == "cuda":
        ort.preload_dlls()
    session = ort.InferenceSession(f"{ROOT}/onnx/model.onnx", options, providers=[provider])
    if provider not in session.get_providers():
        raise RuntimeError("onnxruntime did not start on the GPU")
    one = lambda value: np.array([value], dtype=np.float32)

    def sentence(text, voice, speed, pitch_shift, pitch_range):
        phones = dizione.phonemize(text)
        audio = session.run(None, {
            "tokens": np.array([phones.ids], dtype=np.int64),
            "stress": np.array([phones.stress], dtype=np.int64),
            "voice": np.array([VOICE_IDS[voice]], dtype=np.int64),
            "speed": one(speed),
            "pitch_shift": one(pitch_shift),
            "pitch_range": one(pitch_range),
        })[0]
        audio = np.asarray(audio).reshape(-1)
        return audio * min(1.0, 0.99 / max(float(np.abs(audio).max()), 1e-9))

    def synth(text, voice, speed=1.0, pitch_shift=0.0, pitch_range=1.0):
        parts = [part if part[-1] in ".!?" else part + "." for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part]
        return wav_bytes(np.concatenate([sentence(part, voice, speed, pitch_shift, pitch_range) for part in parts]), 24000)

    return synth
