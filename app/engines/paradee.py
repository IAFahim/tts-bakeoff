from paradee import Paradee

from . import wav_bytes

ROOT = "/lab/models/paradee"


def load():
    model = Paradee(version="1.3", model_path=f"{ROOT}/onnx/paradee_int8.onnx", config_path=f"{ROOT}/config.json", threads=4)

    def synth(text, voice):
        return wav_bytes(model(text, voice=voice), 24000)

    return synth
