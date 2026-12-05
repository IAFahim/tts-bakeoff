import pickle

import torch

from . import DEVICE, THREADS, wav_bytes

MODEL = "/lab/models/veena/model"
SNAC_MODEL = "/lab/models/veena/snac"
START_OF_SPEECH = 128257
END_OF_SPEECH = 128258
START_OF_HUMAN = 128259
END_OF_HUMAN = 128260
START_OF_AI = 128261
END_OF_AI = 128262
AUDIO_BASE = 128266


def load():
    from snac import SNAC
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(THREADS)
    device = "cuda:0" if DEVICE == "cuda" else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, torch_dtype=torch.bfloat16, device_map={"": device}, local_files_only=True
    ).eval()
    try:
        snac_model = SNAC.from_pretrained(SNAC_MODEL)
    except (pickle.UnpicklingError, RuntimeError):
        snac_model = SNAC.from_config(f"{SNAC_MODEL}/config.json")
        snac_model.load_state_dict(torch.load(f"{SNAC_MODEL}/pytorch_model.bin", map_location="cpu", weights_only=False))
    snac_model = snac_model.to(device).eval()

    def synth(text, voice, temperature=0.4, top_p=0.9):
        torch.manual_seed(42)
        if DEVICE == "cuda":
            torch.cuda.manual_seed_all(42)
        prompt_tokens = tokenizer.encode(f"<spk_{voice}> {text}", add_special_tokens=False)
        input_tokens = [START_OF_HUMAN, *prompt_tokens, END_OF_HUMAN, START_OF_AI, START_OF_SPEECH]
        input_ids = torch.tensor([input_tokens], device=device)
        attention_mask = torch.ones_like(input_ids)
        max_new_tokens = min(max(int(len(text) * 1.5) * 7 + 70, 350), 1400)
        with torch.inference_mode():
            output = model.generate(
                input_ids,
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=temperature,
                top_p=top_p,
                repetition_penalty=1.05,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=[END_OF_SPEECH, END_OF_AI],
            )
        generated = output[0][len(input_tokens):].tolist()
        snac_tokens = [tok for tok in generated if AUDIO_BASE <= tok < AUDIO_BASE + 7 * 4096]
        usable = (len(snac_tokens) // 7) * 7
        codes_0, codes_1, codes_2 = [], [], []
        for i in range(0, usable, 7):
            frame = [snac_tokens[i + k] - AUDIO_BASE - k * 4096 for k in range(7)]
            if any(c < 0 or c > 4095 for c in frame):
                continue
            codes_0.append(frame[0])
            codes_1.extend((frame[1], frame[4]))
            codes_2.extend((frame[2], frame[3], frame[5], frame[6]))
        if not codes_0:
            raise ValueError("no valid SNAC audio tokens generated")
        codes = [torch.tensor(lvl, dtype=torch.int32, device=device).unsqueeze(0) for lvl in (codes_0, codes_1, codes_2)]
        with torch.inference_mode():
            audio = snac_model.decode(codes)
        return wav_bytes(audio.squeeze().float().cpu().numpy(), 24000)

    return synth
