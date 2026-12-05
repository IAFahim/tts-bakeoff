import onnxruntime as ort
from paradee import Paradee
from paradee.tts import DURATIONS, _with_output

from . import DEVICE, THREADS, wav_bytes

ROOT = "/lab/models/paradee"


def load():
    name = "paradee" if DEVICE == "cuda" else "paradee_int8"
    model = Paradee(version="1.3", model_path=f"{ROOT}/onnx/{name}.onnx", config_path=f"{ROOT}/config.json", threads=THREADS)
    if DEVICE == "cuda":
        ort.preload_dlls()
        with open(f"{ROOT}/onnx/{name}.onnx", "rb") as source:
            graph = _with_output(source.read(), DURATIONS)
        model.session = ort.InferenceSession(graph, providers=["CUDAExecutionProvider"])
        if "CUDAExecutionProvider" not in model.session.get_providers():
            raise RuntimeError("onnxruntime did not start on the GPU")

    def synth(text, voice, speed=1.0):
        return wav_bytes(model(text, voice=voice, speed=speed), 24000)

    return synth
