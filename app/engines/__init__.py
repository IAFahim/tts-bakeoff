import io
import os
import wave

DEVICE = os.environ.get("ENGINE_DEVICE", "cpu")
THREADS = int(os.environ.get("ENGINE_THREADS", "4"))


def wav_bytes(samples, rate):
    import numpy as np

    data = np.clip(np.asarray(samples, dtype=np.float32).reshape(-1), -1.0, 1.0)
    out = io.BytesIO()
    with wave.open(out, "wb") as clip:
        clip.setnchannels(1)
        clip.setsampwidth(2)
        clip.setframerate(int(rate))
        clip.writeframes((data * 32767).astype("<i2").tobytes())
    return out.getvalue()
