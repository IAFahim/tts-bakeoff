import importlib.util
import io
from pathlib import Path

import soundfile

from . import DEVICE, THREADS, wav_bytes

ROOT = Path("/lab/models/inflect_micro")


def load():
    spec = importlib.util.spec_from_file_location("inflect_cli", ROOT / "synthesize.py")
    cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cli)
    cli.verify_candidate(ROOT)
    runtime = cli.load_runtime(ROOT, "micro", DEVICE)
    runtime[3].set_num_threads(THREADS)
    normalize = cli.load_numeric(ROOT)

    def synth(text, voice):
        raw, _ = cli.render_prepared(cli.prepare_text(text, normalize, "conservative"), voice, runtime, 42)
        samples, rate = soundfile.read(io.BytesIO(raw), dtype="float32")
        return wav_bytes(samples, rate)

    return synth
