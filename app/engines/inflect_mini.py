import importlib.util
import io
import sys
from pathlib import Path

import soundfile

from . import DEVICE, THREADS, wav_bytes

ROOT = Path("/lab/models/inflect_mini/core")


def load():
    spec = importlib.util.spec_from_file_location("inflect_mini_cli", ROOT / "synthesize.py")
    release = importlib.util.module_from_spec(spec)
    sys.modules["inflect_mini_cli"] = release
    spec.loader.exec_module(release)
    release.verify(ROOT)
    cli, runtime, enhancer = release.load_selected("mini", DEVICE, runtime="cuda-source" if DEVICE == "cuda" else "canonical", root=ROOT)
    runtime[3].set_num_threads(THREADS)
    normalize = cli.load_numeric(ROOT / "baseline")

    def synth(text, voice):
        raw, _ = release.render(cli.prepare_text(text, normalize, "conservative"), voice, runtime, enhancer, 42, "PCM_16")
        samples, rate = soundfile.read(io.BytesIO(raw), dtype="float32")
        return wav_bytes(samples, rate)

    return synth
