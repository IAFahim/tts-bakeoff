import torch

from . import DEVICE, THREADS, wav_bytes

MODEL = "/lab/models/omnivoice"
VOICES = {
    "american_female": "female, young adult, moderate pitch, american accent",
    "american_male": "male, young adult, moderate pitch, american accent",
}


def load():
    from omnivoice import OmniVoice

    torch.set_num_threads(THREADS)
    device = "cuda:0" if DEVICE == "cuda" else "cpu"
    dtype = torch.float16 if DEVICE == "cuda" else torch.float32
    model = OmniVoice.from_pretrained(
        MODEL,
        device_map=device,
        dtype=dtype,
        attn_implementation="sdpa",
    )
    model.eval()

    def synth(text, voice):
        torch.manual_seed(42)
        if DEVICE == "cuda":
            torch.cuda.manual_seed_all(42)
        with torch.inference_mode():
            audios = model.generate(
                text=text,
                language="en",
                instruct=VOICES[voice],
                normalize_text=False,
            )
        audio = audios[0]
        if hasattr(audio, "detach"):
            audio = audio.detach().float().cpu().numpy()
        return wav_bytes(audio, model.sampling_rate)

    return synth
