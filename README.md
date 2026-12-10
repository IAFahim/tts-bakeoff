# TTS bake-off

Text-to-speech models compared on one Linux box with an RTX 3060 12 GB. Listen to the expressive demos and the four shared benchmark sentences.
Phonon 40M and Reverb-TTS are for non-commercial use only (CC-BY-NC-4.0), including their samples.
Pocket TTS may not be used to copy or fake a real person's voice without consent, or to deceive.
Fish Audio S2 Pro is for research and non-commercial use only (Fish Audio Research License).
Audio8 "Realistic 0.6b" now redirects to "Realistic Air", the version used by the lab service.

## Expressive showcase

Three shared scenes test delight, suspense and urgency through the wording. The feature demos use each model's available controls, including matched lines for comparing direction and settings. Each result file records the prompt, voice, settings and measurements. [Exact scene texts](app/showcase.json)

Drama 3's whisper had about 3% of the plain take's RMS amplitude on the same words. [Plain delivery](samples/showcase/drama3/plain.wav) · [Whisper](samples/showcase/drama3/whispers.wav) · [Three-character scene](samples/showcase/drama3/station-scene.wav)

Libra read the same line in 5.04 seconds with the excited preset and fast pace, and 7.92 seconds with the sad preset and slow pace. [Excited](samples/showcase/libra/excited.wav) · [Sad](samples/showcase/libra/sad.wav)

| Model | Recommended starting settings | Delight | Suspense | Urgency | Feature demos and results |
|---|---|---|---|---|---|
| Kokoro 82M | GPU. Kokoro voices at 1.0× for dialogue. Try 0.82× for a slower read. | [play](samples/showcase/kokoro/delight.wav) · neutral | [play](samples/showcase/kokoro/suspense.wav) · surprised | [play](samples/showcase/kokoro/urgency.wav) · neutral | [Slow narrator, same line](samples/showcase/kokoro/slow.wav) · [Fast narrator, same line](samples/showcase/kokoro/fast.wav) · [Results](samples/showcase/kokoro/result.json) |
| Paradee 8M v1.3 | CPU. INT8 ONNX at 1.0× on CPU. The French sample uses ff_siwis. | [play](samples/showcase/paradee/delight.wav) · neutral | [play](samples/showcase/paradee/suspense.wav) · surprised | [play](samples/showcase/paradee/urgency.wav) · neutral | [Slow narrator, same line](samples/showcase/paradee/slow.wav) · [Fast narrator, same line](samples/showcase/paradee/fast.wav) · [French radio line](samples/showcase/paradee/french.wav) · [Results](samples/showcase/paradee/result.json) |
| Ming 3.0 TTS 0.5B | GPU. Built-in IP voices for character reads. FREEFORM takes the direction in a separate instruction. | [play](samples/showcase/ming/delight.wav) · neutral | [play](samples/showcase/ming/suspense.wav) · neutral | [play](samples/showcase/ming/urgency.wav) · neutral | [Excited direction](samples/showcase/ming/excited.wav) · [Sad direction](samples/showcase/ming/sad.wav) · [Whisper direction](samples/showcase/ming/whisper.wav) · [Built-in voice with a sigh cue](samples/showcase/ming/events.wav) · [Spanish language mode](samples/showcase/ming/spanish.wav) · [Results](samples/showcase/ming/result.json) |
| Pocket TTS | GPU. Cache the Alba and Marius speaker states. Use a short reference WAV for a custom voice. | [play](samples/showcase/pocket/delight.wav) · neutral | [play](samples/showcase/pocket/suspense.wav) · unknown | [play](samples/showcase/pocket/urgency.wav) · neutral | [Built-in voice comparison](samples/showcase/pocket/stock.wav) · [Synthetic reference voice](samples/showcase/pocket/reference.wav) · [Results](samples/showcase/pocket/result.json) |
| Phonon 40M | CPU. Q8, temperature 0.30 for the stock take. The 0.65 take explores sampling variation. | [play](samples/showcase/phonon40/delight.wav) · neutral | [play](samples/showcase/phonon40/suspense.wav) · surprised | [play](samples/showcase/phonon40/urgency.wav) · neutral | [Default-temperature reassurance](samples/showcase/phonon40/stock.wav) · [Higher temperature, same line](samples/showcase/phonon40/variation.wav) · [Numbers, units and timing](samples/showcase/phonon40/announcement.wav) · [Results](samples/showcase/phonon40/result.json) |
| Audio8 TTS Realistic | GPU. BF16 service. Seed 7, temperature 0.70, top-p 0.90 and top-k 50 for the stock take. | [play](samples/showcase/audio8/delight.wav) · neutral | [play](samples/showcase/audio8/suspense.wav) · sad | [play](samples/showcase/audio8/urgency.wav) · neutral | [Seed 7, temperature 0.7](samples/showcase/audio8/stock.wav) · [Seed 7, temperature 0.5](samples/showcase/audio8/cool.wav) · [Synthetic reference voice](samples/showcase/audio8/reference.wav) · [Results](samples/showcase/audio8/result.json) |
| tiny-voca 4.5M | CPU. CPU ONNX. Speed 1.0, pitch shift 0 and pitch range 1.0 for ordinary speech. | [play](samples/showcase/tinyvoca/delight.wav) · angry | [play](samples/showcase/tinyvoca/suspense.wav) · surprised | [play](samples/showcase/tinyvoca/urgency.wav) · happy | [Lower pitch and narrower range](samples/showcase/tinyvoca/restrained.wav) · [Higher pitch and wider range](samples/showcase/tinyvoca/animated.wav) · [Results](samples/showcase/tinyvoca/result.json) |
| Inflect Micro v3 | GPU. Micro core, seed 42 and conservative number normalization. | [play](samples/showcase/inflect_micro/delight.wav) · neutral | [play](samples/showcase/inflect_micro/suspense.wav) · surprised | [play](samples/showcase/inflect_micro/urgency.wav) · neutral | [Numbers and formatting](samples/showcase/inflect_micro/announcement.wav) · [Narration with pauses](samples/showcase/inflect_micro/monologue.wav) · [Results](samples/showcase/inflect_micro/result.json) |
| nano-edge-tts standalone | GPU. 24 kHz English, seed 0 and speed 1.0. Rate samples use the same voice and text. | [play](samples/showcase/nano/delight.wav) · neutral | [play](samples/showcase/nano/suspense.wav) · surprised | [play](samples/showcase/nano/urgency.wav) · neutral | [Slow narrator, same line](samples/showcase/nano/slow.wav) · [Fast narrator, same line](samples/showcase/nano/fast.wav) · [Results](samples/showcase/nano/result.json) |
| Phonon 31M | CPU. Q8, temperature 0.30 for the stock take. The 0.65 take explores sampling variation. | [play](samples/showcase/phonon31/delight.wav) · neutral | [play](samples/showcase/phonon31/suspense.wav) · surprised | [play](samples/showcase/phonon31/urgency.wav) · unknown | [Default-temperature reassurance](samples/showcase/phonon31/stock.wav) · [Higher temperature, same line](samples/showcase/phonon31/variation.wav) · [Numbers, units and timing](samples/showcase/phonon31/announcement.wav) · [Results](samples/showcase/phonon31/result.json) |
| Inflect Mini v3 | GPU. Native 24 kHz on CUDA for narration, optional 48 kHz enhancement, and a CPU event renderer. | [play](samples/showcase/inflect_mini/delight.wav) · neutral | [play](samples/showcase/inflect_mini/suspense.wav) · surprised | [play](samples/showcase/inflect_mini/urgency.wav) · neutral | [Numbers and formatting](samples/showcase/inflect_mini/announcement.wav) · [Narration with pauses](samples/showcase/inflect_mini/monologue.wav) · [Cassidy with gasp and laugh](samples/showcase/inflect_mini/events.wav) · [Same narration with 48 kHz enhancement](samples/showcase/inflect_mini/monologue-48k.wav) · [Results](samples/showcase/inflect_mini/result.json) |
| Reverb-TTS 297M | GPU. FP32, speed 1.0 for the preset. The reference supplies the cloned voice and delivery. | [play](samples/showcase/reverb/delight.wav) · surprised | [play](samples/showcase/reverb/suspense.wav) · surprised | [play](samples/showcase/reverb/urgency.wav) · happy | [Preset voice comparison](samples/showcase/reverb/stock.wav) · [Synthetic reference voice](samples/showcase/reverb/reference.wav) · [Slower preset delivery](samples/showcase/reverb/slow.wav) · [Spanish with the narrator preset](samples/showcase/reverb/spanish.wav) · [Results](samples/showcase/reverb/result.json) |
| Fish Audio S2 Pro 5B (Q8_0 GGUF) | GPU. Q8_0 GGUF, 2,048-token context, seed 1. Inline tags steer delivery and speaker switches. | [play](samples/showcase/s2pro/delight.wav) · happy | [play](samples/showcase/s2pro/suspense.wav) · sad | [play](samples/showcase/s2pro/urgency.wav) · surprised | [No direction, same line](samples/showcase/s2pro/plain.wav) · [Excited direction](samples/showcase/s2pro/excited.wav) · [Sad direction](samples/showcase/s2pro/sad.wav) · [Whisper direction](samples/showcase/s2pro/whisper.wav) · [Two speakers with live direction](samples/showcase/s2pro/dialogue.wav) · Reference take missed the script · [Three-character station scene](samples/showcase/s2pro/station-scene.wav) · [Results](samples/showcase/s2pro/result.json) |
| Veena 3B | GPU. BF16, temperature 0.40, top-p 0.90, repetition penalty 1.05 and seed 42. | [play](samples/showcase/veena/delight.wav) · neutral | [play](samples/showcase/veena/suspense.wav) · surprised | [play](samples/showcase/veena/urgency.wav) · neutral | [Hindi storyteller](samples/showcase/veena/hindi.wav) · [Hindi and English, temperature 0.4](samples/showcase/veena/code-mix.wav) · [Hindi and English, temperature 0.65](samples/showcase/veena/code-mix-warm.wav) · [Results](samples/showcase/veena/result.json) |
| Libra TTS 0.3B | GPU. CUDA, seed 0. Use named styles with pace and inline sound tags as needed. | [play](samples/showcase/libra/delight.wav) · neutral | [play](samples/showcase/libra/suspense.wav) · surprised | [play](samples/showcase/libra/urgency.wav) · surprised | [Excited](samples/showcase/libra/excited.wav) · [Sad](samples/showcase/libra/sad.wav) · [Whispering](samples/showcase/libra/whisper.wav) · [Sigh and laugh in context](samples/showcase/libra/events.wav) · [French narration](samples/showcase/libra/french.wav) · [Results](samples/showcase/libra/result.json) |
| OmniVoice 0.6B | GPU. FP16 with SDPA and explicit voice attributes or a synthetic reference. The delight take uses seed 43. | [play](samples/showcase/omnivoice/delight.wav) · happy | [play](samples/showcase/omnivoice/suspense.wav) · neutral | [play](samples/showcase/omnivoice/urgency.wav) · neutral | [Designed British storyteller](samples/showcase/omnivoice/designed.wav) · [Designed American whisper](samples/showcase/omnivoice/whisper.wav) · [Sigh and laughter](samples/showcase/omnivoice/events.wav) · [Synthetic reference voice](samples/showcase/omnivoice/reference.wav) · [Spanish language mode](samples/showcase/omnivoice/spanish.wav) · [Results](samples/showcase/omnivoice/result.json) |
| Fish Audio Drama 3 | GPU. Q4_K_M, 4,096-token context, CPU MoE offload, GPU expert cache 0 MiB and seed 1. | [play](samples/showcase/drama3/delight.wav) · angry | [play](samples/showcase/drama3/suspense.wav) · sad | [play](samples/showcase/drama3/urgency.wav) · angry | [No direction, same line](samples/showcase/drama3/plain.wav) · [Excited direction](samples/showcase/drama3/excited.wav) · [Sad direction](samples/showcase/drama3/sad.wav) · [Whisper direction](samples/showcase/drama3/whispers.wav) · [Two speakers with live direction](samples/showcase/drama3/dialogue.wav) · [Three-character station scene](samples/showcase/drama3/station-scene.wav) · [Results](samples/showcase/drama3/result.json) |

Whisper small checks the words. Emotion2vec+ large labels the shared scenes and records its scores for every clip. Listen to judge the delivery and use the classifier labels as a second opinion. Reference-based demos use the [synthetic Kokoro suspense clip](samples/showcase/kokoro/suspense.wav).

<details>
<summary>Reproduce the showcase</summary>

On the lab host, use the checked-in app files in `~/tts-lab/app`. Run `./lab.sh showcase kokoro` to generate the synthetic reference first. Pass model IDs to `./lab.sh showcase` and run `./lab.sh showcase --check` to transcribe and score the saved WAVs. The runner writes to `~/tts-lab/out/showcase`.

Audio8 and Drama 3 use their existing local servers. Set `AUDIO8_URL` or `DRAMA3_URL` to the respective loopback URL on the box when running those IDs. For Drama 3 the tested server flags and weight hashes are in the [benchmark results](other-models/drama-3.json).

</details>

## Sentences

1. Hello! This is a test of a small speech model running on our own machine at home.
2. The meeting moved to 3:30 pm on March 14th, so we have about 45 minutes left.
3. Wait, are you serious? I really thought you had forgotten my birthday!
4. The rain stopped just before sunrise, and for a long while nobody in the old house wanted to say a word.

## Speed, one request at a time

Time is the best of three warm runs of sentence 1. CPU uses 4 threads. A model runs on the GPU only if the GPU is at least 20% faster than the CPU.
The first request after a model loads is slower than these warm times. Each run waited for the CI runner to be idle before starting.
"Words heard" is a rough check by Whisper small that the words are in the 8 clips. It says nothing about how nice a voice sounds. A clip that came out short on the first pass is checked again, cut at its pauses.

| Model | Status | Runs on | GPU time | CPU time | Speech made | Memory | Weights | License | Words heard |
|---|---|---|---|---|---|---|---|---|---|
| [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) | works | GPU | 0.072 s | 1.155 s | 5.15 s | 912 MB VRAM, loads in 8.14 s | 328.3 MB | Apache-2.0 | 134 of 134 |
| [Paradee 8M v1.3](https://huggingface.co/sahilmahendrakar/Paradee-8M-v1.3) | works | CPU | 0.07 s | 0.082 s | 6.0 s | 566 MB RAM, loads in 0.46 s | 43.2 MB | Apache-2.0 | 134 of 134 |
| [Ming 3.0 TTS 0.5B](https://huggingface.co/inclusionAI/Ming-3.0-tts-0.5B) | works | GPU | 2.58 s | 9.481 s | 4.9 s | 3130 MB VRAM, loads in 8.03 s | 3003.3 MB | MIT | 134 of 134 |
| [Pocket TTS](https://huggingface.co/kyutai/pocket-tts) | works | GPU | 0.299 s | 1.203 s | 4.24 s | 848 MB VRAM, loads in 6.54 s | 231.8 MB | CC-BY-4.0 (gated, accepted by the owner) | 134 of 134 |
| [Phonon 40M](https://huggingface.co/gradium/phonon-40m-en) | works | CPU | not tried | 0.296 s | 5.2 s | 416 MB RAM, loads in 0.08 s | 76.0 MB | CC-BY-NC-4.0, no commercial use (gated, accepted by the owner) | 134 of 134 |
| [Audio8 TTS Realistic (the running service)](https://huggingface.co/Edge0/Audio8-TTS-Realistic-Air) | works | GPU | 3.915 s | not tried | 5.34 s | about 1.2 GB VRAM, already running | already installed | Apache-2.0 | 134 of 134 |
| [tiny-voca 4.5M](https://huggingface.co/n4ze3m/tiny-voca) | works | CPU | 0.131 s | 0.038 s | 5.01 s | 138 MB RAM, loads in 0.3 s | 26.8 MB | Apache-2.0 | 134 of 134 |
| [Inflect Micro v3](https://huggingface.co/owensong/Inflect-Micro-v3) | works | GPU | 0.041 s | 0.111 s | 5.03 s | 364 MB VRAM, loads in 7.71 s | 62.4 MB | Apache-2.0 | 134 of 134 |
| [nano-edge-tts standalone](https://huggingface.co/drmhse/nano-edge-tts-standalone) | works | GPU | 0.012 s | 0.039 s | 5.17 s | 214 MB VRAM, loads in 1.92 s | 52.1 MB | Apache-2.0 | 134 of 134 |
| [Phonon 31M](https://huggingface.co/gradium/phonon-31m-en) | works | CPU | not tried | 0.268 s | 5.04 s | 405 MB RAM, loads in 0.12 s | 65.9 MB | Apache-2.0 | 134 of 134 |
| [Inflect Mini v3](https://huggingface.co/owensong/Inflect-Mini-v3) | works | GPU | 0.073 s | 1.146 s | 5.58 s | 516 MB VRAM, loads in 9.18 s | 258.7 MB | Apache-2.0 | 134 of 134 |
| [Reverb-TTS 297M](https://huggingface.co/software-mansion/Reverb-TTS) | works | GPU | 0.17 s | 5.141 s | 5.1 s | 1740 MB VRAM, loads in 7.57 s | 1996.9 MB | CC-BY-NC-4.0, no commercial use (code Apache-2.0) | 134 of 134 |
| [Fish Audio S2 Pro 5B (Q8_0 GGUF)](https://huggingface.co/fishaudio/s2-pro) | works | GPU | 4.863 s | 25.91 s | 5.29 s | 8078 MB VRAM, loads in 6.04 s | 6336.8 MB | Fish Audio Research License, non-commercial | 134 of 134 |
| [Veena 3B](https://huggingface.co/maya-research/Veena) | works | GPU | 9.069 s | not tried | 4.52 s | 7440 MB VRAM, loads in 8.2 s | 7673.9 MB | Apache-2.0 | 134 of 134 |
| [Libra TTS 0.3B](https://huggingface.co/Ekam/Libra-TTS) | works | GPU | 0.909 s | 5.59 s | 5.52 s | 1834 MB VRAM, loads in 3.69 s | 2741.4 MB | Apache-2.0 | 134 of 134 |
| [OmniVoice 0.6B](https://huggingface.co/k2-fsa/OmniVoice) | works | GPU | 0.711 s | 36.293 s | 4.96 s | 2242 MB VRAM, loads in 7.85 s | 3267.5 MB | CC-BY-NC weights, Apache-2.0 code | 134 of 134 |

## Many requests at once

N copies of the model each make sentence 1 three times, all at the same moment. On CPU each copy gets 6/N threads.
"Best N" is the fewest copies that reach 90% of the top total speed.
"Speech per second" is seconds of speech made per second of waiting: 20x keeps up with about 20 listeners.
Everything ran inside a limit of 6 of the box's 12 CPU threads, with the existing audio8 service holding about 1.3 GB of VRAM.

| Model | On | Best N | Speech per second | Wait, middle / worst | Memory at best | All steps | Why it stopped |
|---|---|---|---|---|---|---|---|
| Kokoro 82M | GPU | 1 | 70.03x | 0.073 s / 0.076 s | 912 MB VRAM | 1: 70.03x, 2: 72.28x, 4: 74.18x | next step would pass the lab's 12 GB RAM limit |
| Kokoro 82M | CPU | 1 | 6.65x | 0.768 s / 0.794 s | 1712 MB RAM | 1: 6.65x, 2: 6.33x, 4: 5.17x | next step would pass the lab's 12 GB RAM limit |
| Paradee 8M v1.3 | GPU | 4 | 212.8x | 0.099 s / 0.127 s | 1557 MB VRAM | 1: 84.65x, 2: 153.22x, 4: 212.8x, 8: 226.27x | more at once stopped adding speed |
| Paradee 8M v1.3 | CPU | 8 | 138.92x | 0.322 s / 0.42 s | 4524 MB RAM | 1: 70.29x, 2: 104.11x, 4: 119.24x, 8: 138.92x, 16: 99.35x | more at once stopped adding speed |
| Ming 3.0 TTS 0.5B | GPU | 2 | 3.17x | 3.097 s / 3.099 s | 6259 MB VRAM | 1: 1.93x, 2: 3.17x | next step would not fit in VRAM beside audio8 |
| Ming 3.0 TTS 0.5B | CPU | 2 | 0.82x | 11.948 s / 12.25 s | 5880 MB RAM | 1: 0.55x, 2: 0.82x | next step would pass the lab's 12 GB RAM limit |
| Pocket TTS | GPU | 2 | 16.22x | 0.534 s / 0.568 s | 1442 MB VRAM | 1: 14.03x, 2: 16.22x, 4: 17.11x | next step would pass the lab's 12 GB RAM limit |
| Pocket TTS | CPU | 4 | 7.92x | 2.225 s / 2.302 s | 5335 MB RAM | 1: 4.38x, 2: 3.38x, 4: 7.92x | next step would pass the lab's 12 GB RAM limit |
| Phonon 40M | CPU | 1 | 16.21x | 0.32 s / 0.325 s | 409 MB RAM | 1: 16.21x, 2: 11.85x, 4: 8.37x, 8: 8.66x | more at once stopped adding speed |
| Audio8 TTS Realistic (the running service) | GPU | 1 | 1.36x | 3.917 s / 3.924 s | service | 1: 1.36x, 2: 1.36x, 4: 1.36x | reached the highest level tried |
| tiny-voca 4.5M | GPU | 1 | 38.29x | 0.131 s / 0.131 s | 198 MB VRAM | 1: 38.29x, 2: 38.1x, 4: 38.45x, 8: 38.1x | more at once stopped adding speed |
| tiny-voca 4.5M | CPU | 8 | 267.72x | 0.112 s / 0.198 s | 1091 MB RAM | 1: 125.48x, 2: 198.01x, 4: 225.39x, 8: 267.72x, 16: 191.17x | more at once stopped adding speed |
| Inflect Micro v3 | GPU | 4 | 189.08x | 0.098 s / 0.114 s | 1453 MB VRAM | 1: 117.22x, 2: 165.11x, 4: 189.08x | next step would pass the lab's 12 GB RAM limit |
| Inflect Micro v3 | CPU | 8 | 87.85x | 0.42 s / 0.536 s | 8841 MB RAM | 1: 50.16x, 2: 64.74x, 4: 74.61x, 8: 87.85x | next step would pass the lab's 12 GB RAM limit |
| nano-edge-tts standalone | GPU | 4 | 959.91x | 0.018 s / 0.025 s | 853 MB VRAM | 1: 476.34x, 2: 701.48x, 4: 959.91x | next step would pass the lab's 12 GB RAM limit |
| nano-edge-tts standalone | CPU | 8 | 255.94x | 0.147 s / 0.201 s | 6248 MB RAM | 1: 114.49x, 2: 115.27x, 4: 224.68x, 8: 255.94x | next step would pass the lab's 12 GB RAM limit |
| Phonon 31M | CPU | 1 | 18.36x | 0.276 s / 0.282 s | 415 MB RAM | 1: 18.36x, 2: 13.32x, 4: 9.56x, 8: 9.69x | more at once stopped adding speed |
| Inflect Mini v3 | GPU | 1 | 74.05x | 0.075 s / 0.078 s | 516 MB VRAM | 1: 74.05x, 2: 76.69x, 4: 80.63x | next step would pass the lab's 12 GB RAM limit |
| Inflect Mini v3 | CPU | 1 | 7.37x | 0.746 s / 0.783 s | 1215 MB RAM | 1: 7.37x, 2: 6.77x, 4: 6.33x, 8: 6.89x | more at once stopped adding speed |
| Reverb-TTS 297M | GPU | 1 | 30.19x | 0.171 s / 0.171 s | 1740 MB VRAM | 1: 30.19x, 2: 28.52x | next step would pass the lab's 12 GB RAM limit |
| Reverb-TTS 297M | CPU | 1 | 1.72x | 2.987 s / 2.996 s | 2969 MB RAM | 1: 1.72x, 2: 1.46x | next step would pass the lab's 12 GB RAM limit |
| Fish Audio S2 Pro 5B (Q8_0 GGUF) | GPU | 1 | 1.09x | 4.863 s / 4.865 s | 8078 MB VRAM | 1: 1.09x | next step would not fit in VRAM beside audio8 |
| Fish Audio S2 Pro 5B (Q8_0 GGUF) | CPU | 1 | 0.2x | 24.414 s / 24.501 s | 7891 MB RAM | 1: 0.2x | next step would pass the lab's 12 GB RAM limit |
| Veena 3B | GPU | 1 | 0.5x | 9.08 s / 9.082 s | 7440 MB VRAM | 1: 0.5x | next step would not fit in VRAM beside audio8 |
| Libra TTS 0.3B | GPU | 1 | 6.05x | 0.913 s / 0.915 s | 1834 MB VRAM | 1: 6.05x, 2: 5.72x, 4: 5.72x | next step would not fit in VRAM beside audio8 |
| Libra TTS 0.3B | CPU | 2 | 1.31x | 8.332 s / 8.531 s | 4414 MB RAM | 1: 1.01x, 2: 1.31x, 4: 1.39x | next step would pass the lab's 12 GB RAM limit |
| OmniVoice 0.6B | GPU | 1 | 6.93x | 0.716 s / 0.717 s | 2242 MB VRAM | 1: 6.93x, 2: 6.62x | next step would pass the lab's 12 GB RAM limit |
| OmniVoice 0.6B | CPU | 1 | 0.25x | 20.167 s / 20.294 s | 2949 MB RAM | 1: 0.25x, 2: 0.2x | next step would pass the lab's 12 GB RAM limit |

## Fish Audio Drama 3

This standalone run used llama.cpp on the RTX 3060 12 GB and Ryzen 5 8500G. The Q4_K_M backbone and BF16 audio projector total 23.50 GB on disk. The server used a 4,096-token context, six CPU threads, and CPU MoE offload. [GGUF weights](https://huggingface.co/ggml-org/drama-3-GGUF)

| GPU expert cache | Server ready | Best warm sentence 1 | Speech per second across 8 clips | Highest sampled VRAM | Words heard |
|---|---|---|---|---|---|
| 0 MiB | 5.41 s | 5.546 s | 1.09x | 6,683 MiB | 134 of 134 |
| 4,096 MiB | 6.86 s | 6.669 s | 0.79x | 10,781 MiB | 134 of 134 |

Word counts use normalized Whisper small transcripts, with a retry at pauses for clips with mismatches. The voice-cloning request returned HTTP 400 because this GGUF build lacks a voice encoder. [Raw results](other-models/drama-3.json) · [Model card](https://huggingface.co/fishaudio/drama-3) · [Model license](https://huggingface.co/fishaudio/drama-3/blob/main/LICENSE)

The 44.1 kHz mono samples below use `--moe-cache-mib 0`.

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| speaker_0 | [play](samples/drama3/speaker_0-1.wav) | [play](samples/drama3/speaker_0-2.wav) | [play](samples/drama3/speaker_0-3.wav) | [play](samples/drama3/speaker_0-4.wav) |
| speaker_1 | [play](samples/drama3/speaker_1-1.wav) | [play](samples/drama3/speaker_1-2.wav) | [play](samples/drama3/speaker_1-3.wav) | [play](samples/drama3/speaker_1-4.wav) |

[Play the two-speaker dialogue with sigh and laugh tags](samples/drama3/multi_tags.wav)


## VelvetVoice

VelvetVoice by Yatharth Sharma uses CC BY 4.0 model weights and Apache-2.0 code. [Source and license](https://github.com/ysharma3501/VelvetVoice/tree/5207936520146cd2501cfb238fc994652a57f8fc)

Mini at 24 kHz on CUDA was the fastest tested setting at 92.92× real time and had zero Whisper word edits across the eight clips. Small at 24 kHz recovered all words on CPU. The expressive demos use Small with 48 kHz enhancement. [Model card](https://huggingface.co/YatharthS/VelvetVoice) · [Raw results](other-models/velvetvoice.json)

Warm timing is the median of three batch-one runs of sentence 1. Streaming is measured separately at 24 kHz. Peak GPU memory is PyTorch reserved memory during the full run, including batches of up to eight.

| Bundle | Device | Output | Warm time | Speech per second | First stream chunk | Peak GPU memory | Word edits across 8 clips |
|---|---|---|---|---|---|---|---|
| Mini | CPU | 24 kHz | 0.3117 s | 16.68x | 28 ms | — | 2 / 134 |
| Mini | CPU | 48 kHz | 0.3615 s | 14.37x | 28 ms | — | 2 / 134 |
| Mini | GPU | 24 kHz | 0.0560 s | 92.92x | 65 ms | 1,458 MiB | 0 / 134 |
| Mini | GPU | 48 kHz | 0.0601 s | 86.40x | 66 ms | 1,524 MiB | 0 / 134 |
| Small | CPU | 24 kHz | 0.3903 s | 13.94x | 38 ms | — | 0 / 134 |
| Small | CPU | 48 kHz | 0.4851 s | 11.21x | 44 ms | — | 0 / 134 |
| Small | GPU | 24 kHz | 0.0672 s | 83.35x | 64 ms | 1,664 MiB | 1 / 134 |
| Small | GPU | 48 kHz | 0.0728 s | 76.96x | 69 ms | 1,732 MiB | 1 / 134 |

The three voice-design takes use identical text. The math demo's word count includes differences in how Whisper formats numerals.

| Demo | Play | Whisper word edits | Emotion2vec label |
|---|---|---|---|
| Delight | [play](samples/velvetvoice/delight.wav) | 0 | neutral |
| Suspense | [play](samples/velvetvoice/suspense.wav) | 0 | neutral |
| Urgency | [play](samples/velvetvoice/urgency.wav) | 3 | neutral |
| Synthetic reference voice | [play](samples/velvetvoice/reference.wav) | 0 | sad |
| Neural normalization of math notation | [play](samples/velvetvoice/math.wav) | 8 | neutral |
| Bright and fast | [play](samples/velvetvoice/bright.wav) | 0 | happy |
| Sad and slow | [play](samples/velvetvoice/sad.wav) | 0 | neutral |
| Fearful and restrained | [play](samples/velvetvoice/tense.wav) | 0 | happy |


## Emotion listener

[emotion2vec+ large](https://huggingface.co/emotion2vec/emotion2vec_plus_large) does not speak. It hears a clip and names an emotion. Same model as iic/emotion2vec_plus_large (ModelScope), same model.pt SHA-256. License: FunASR Model License 1.1 (ModelScope page says Apache-2.0).

Runs on GPU. Time to hear a 5.15 s clip: GPU 0.028 s, CPU 0.498 s. Memory: 804 MB VRAM. Loads in 7.73 s. Weights: 1945.9 MB.
On its own example file it says: angry.

Many at once on GPU (seconds of audio heard per second): 1: 181.19x, 2: 181.68x. Stopped: next step would pass the lab's 12 GB RAM limit.

Many at once on CPU (seconds of audio heard per second): 1: 16.68x, 2: 14.62x. Stopped: next step would pass the lab's 12 GB RAM limit.

What it heard in each clip. Its guess about synthetic voices is not a quality score.

| Clip | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| Kokoro 82M, af_heart | happy 99% | neutral 100% | happy 42% | happy 59% |
| Kokoro 82M, am_michael | neutral 100% | neutral 100% | unk 92% | neutral 100% |
| Paradee 8M v1.3, af_heart | happy 100% | neutral 100% | happy 91% | neutral 100% |
| Paradee 8M v1.3, am_puck | neutral 100% | neutral 98% | happy 97% | neutral 97% |
| Ming 3.0 TTS 0.5B, US_Emma | neutral 100% | neutral 100% | neutral 46% | neutral 100% |
| Ming 3.0 TTS 0.5B, UK_George | neutral 66% | neutral 100% | happy 82% | neutral 100% |
| Pocket TTS, alba | neutral 94% | neutral 100% | unk 71% | neutral 100% |
| Pocket TTS, marius | neutral 67% | neutral 100% | happy 96% | neutral 100% |
| Phonon 40M, Zoey | happy 100% | neutral 100% | unk 90% | neutral 100% |
| Phonon 40M, Easton | happy 100% | neutral 100% | unk 97% | neutral 100% |
| Audio8 TTS Realistic (the running service), seed-7 | neutral 100% | neutral 100% | unk 96% | neutral 98% |
| Audio8 TTS Realistic (the running service), seed-42 | neutral 100% | neutral 100% | unk 46% | sad 91% |
| tiny-voca 4.5M, F2 | happy 100% | neutral 99% | happy 100% | happy 100% |
| tiny-voca 4.5M, M2 | happy 100% | neutral 100% | happy 91% | neutral 73% |
| Inflect Micro v3, cassidy | neutral 92% | neutral 100% | neutral 37% | neutral 100% |
| Inflect Micro v3, mark | happy 94% | neutral 100% | happy 52% | neutral 100% |
| nano-edge-tts standalone, af_heart | neutral 99% | neutral 100% | happy 84% | neutral 98% |
| nano-edge-tts standalone, am_michael | neutral 96% | neutral 100% | unk 99% | neutral 100% |
| Phonon 31M, Zoey | happy 99% | neutral 100% | unk 88% | neutral 99% |
| Phonon 31M, Easton | happy 100% | neutral 100% | unk 55% | neutral 100% |
| Inflect Mini v3, cassidy | neutral 100% | neutral 97% | neutral 66% | neutral 98% |
| Inflect Mini v3, mark | happy 100% | neutral 100% | unk 81% | neutral 100% |

## Failures

None.

## Listen

### Kokoro 82M

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| af_heart | [play](samples/kokoro/af_heart-1.wav) | [play](samples/kokoro/af_heart-2.wav) | [play](samples/kokoro/af_heart-3.wav) | [play](samples/kokoro/af_heart-4.wav) |
| am_michael | [play](samples/kokoro/am_michael-1.wav) | [play](samples/kokoro/am_michael-2.wav) | [play](samples/kokoro/am_michael-3.wav) | [play](samples/kokoro/am_michael-4.wav) |

### Paradee 8M v1.3

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| af_heart | [play](samples/paradee/af_heart-1.wav) | [play](samples/paradee/af_heart-2.wav) | [play](samples/paradee/af_heart-3.wav) | [play](samples/paradee/af_heart-4.wav) |
| am_puck | [play](samples/paradee/am_puck-1.wav) | [play](samples/paradee/am_puck-2.wav) | [play](samples/paradee/am_puck-3.wav) | [play](samples/paradee/am_puck-4.wav) |

### Ming 3.0 TTS 0.5B

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| US_Emma | [play](samples/ming/US_Emma-1.wav) | [play](samples/ming/US_Emma-2.wav) | [play](samples/ming/US_Emma-3.wav) | [play](samples/ming/US_Emma-4.wav) |
| UK_George | [play](samples/ming/UK_George-1.wav) | [play](samples/ming/UK_George-2.wav) | [play](samples/ming/UK_George-3.wav) | [play](samples/ming/UK_George-4.wav) |

### Pocket TTS

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| alba | [play](samples/pocket/alba-1.wav) | [play](samples/pocket/alba-2.wav) | [play](samples/pocket/alba-3.wav) | [play](samples/pocket/alba-4.wav) |
| marius | [play](samples/pocket/marius-1.wav) | [play](samples/pocket/marius-2.wav) | [play](samples/pocket/marius-3.wav) | [play](samples/pocket/marius-4.wav) |

### Phonon 40M

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| Zoey | [play](samples/phonon40/Zoey-1.wav) | [play](samples/phonon40/Zoey-2.wav) | [play](samples/phonon40/Zoey-3.wav) | [play](samples/phonon40/Zoey-4.wav) |
| Easton | [play](samples/phonon40/Easton-1.wav) | [play](samples/phonon40/Easton-2.wav) | [play](samples/phonon40/Easton-3.wav) | [play](samples/phonon40/Easton-4.wav) |

### Audio8 TTS Realistic (the running service)

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| seed-7 | [play](samples/audio8/seed-7-1.wav) | [play](samples/audio8/seed-7-2.wav) | [play](samples/audio8/seed-7-3.wav) | [play](samples/audio8/seed-7-4.wav) |
| seed-42 | [play](samples/audio8/seed-42-1.wav) | [play](samples/audio8/seed-42-2.wav) | [play](samples/audio8/seed-42-3.wav) | [play](samples/audio8/seed-42-4.wav) |

### tiny-voca 4.5M

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| F2 | [play](samples/tinyvoca/F2-1.wav) | [play](samples/tinyvoca/F2-2.wav) | [play](samples/tinyvoca/F2-3.wav) | [play](samples/tinyvoca/F2-4.wav) |
| M2 | [play](samples/tinyvoca/M2-1.wav) | [play](samples/tinyvoca/M2-2.wav) | [play](samples/tinyvoca/M2-3.wav) | [play](samples/tinyvoca/M2-4.wav) |

### Inflect Micro v3

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| cassidy | [play](samples/inflect_micro/cassidy-1.wav) | [play](samples/inflect_micro/cassidy-2.wav) | [play](samples/inflect_micro/cassidy-3.wav) | [play](samples/inflect_micro/cassidy-4.wav) |
| mark | [play](samples/inflect_micro/mark-1.wav) | [play](samples/inflect_micro/mark-2.wav) | [play](samples/inflect_micro/mark-3.wav) | [play](samples/inflect_micro/mark-4.wav) |

### nano-edge-tts standalone

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| af_heart | [play](samples/nano/af_heart-1.wav) | [play](samples/nano/af_heart-2.wav) | [play](samples/nano/af_heart-3.wav) | [play](samples/nano/af_heart-4.wav) |
| am_michael | [play](samples/nano/am_michael-1.wav) | [play](samples/nano/am_michael-2.wav) | [play](samples/nano/am_michael-3.wav) | [play](samples/nano/am_michael-4.wav) |

### Phonon 31M

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| Zoey | [play](samples/phonon31/Zoey-1.wav) | [play](samples/phonon31/Zoey-2.wav) | [play](samples/phonon31/Zoey-3.wav) | [play](samples/phonon31/Zoey-4.wav) |
| Easton | [play](samples/phonon31/Easton-1.wav) | [play](samples/phonon31/Easton-2.wav) | [play](samples/phonon31/Easton-3.wav) | [play](samples/phonon31/Easton-4.wav) |

### Inflect Mini v3

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| cassidy | [play](samples/inflect_mini/cassidy-1.wav) | [play](samples/inflect_mini/cassidy-2.wav) | [play](samples/inflect_mini/cassidy-3.wav) | [play](samples/inflect_mini/cassidy-4.wav) |
| mark | [play](samples/inflect_mini/mark-1.wav) | [play](samples/inflect_mini/mark-2.wav) | [play](samples/inflect_mini/mark-3.wav) | [play](samples/inflect_mini/mark-4.wav) |

### Reverb-TTS 297M

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| en_female_narrator | [play](samples/reverb/en_female_narrator-1.wav) | [play](samples/reverb/en_female_narrator-2.wav) | [play](samples/reverb/en_female_narrator-3.wav) | [play](samples/reverb/en_female_narrator-4.wav) |
| en_male_narrator_1 | [play](samples/reverb/en_male_narrator_1-1.wav) | [play](samples/reverb/en_male_narrator_1-2.wav) | [play](samples/reverb/en_male_narrator_1-3.wav) | [play](samples/reverb/en_male_narrator_1-4.wav) |

### Fish Audio S2 Pro 5B (Q8_0 GGUF)

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| speaker_0 | [play](samples/s2pro/speaker_0-1.wav) | [play](samples/s2pro/speaker_0-2.wav) | [play](samples/s2pro/speaker_0-3.wav) | [play](samples/s2pro/speaker_0-4.wav) |
| speaker_1 | [play](samples/s2pro/speaker_1-1.wav) | [play](samples/s2pro/speaker_1-2.wav) | [play](samples/s2pro/speaker_1-3.wav) | [play](samples/s2pro/speaker_1-4.wav) |

### Veena 3B

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| kavya | [play](samples/veena/kavya-1.wav) | [play](samples/veena/kavya-2.wav) | [play](samples/veena/kavya-3.wav) | [play](samples/veena/kavya-4.wav) |
| agastya | [play](samples/veena/agastya-1.wav) | [play](samples/veena/agastya-2.wav) | [play](samples/veena/agastya-3.wav) | [play](samples/veena/agastya-4.wav) |

### Libra TTS 0.3B

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| nina | [play](samples/libra/nina-1.wav) | [play](samples/libra/nina-2.wav) | [play](samples/libra/nina-3.wav) | [play](samples/libra/nina-4.wav) |
| bob | [play](samples/libra/bob-1.wav) | [play](samples/libra/bob-2.wav) | [play](samples/libra/bob-3.wav) | [play](samples/libra/bob-4.wav) |

### OmniVoice 0.6B

| Voice | Sentence 1 | Sentence 2 | Sentence 3 | Sentence 4 |
|---|---|---|---|---|
| american_female | [play](samples/omnivoice/american_female-1.wav) | [play](samples/omnivoice/american_female-2.wav) | [play](samples/omnivoice/american_female-3.wav) | [play](samples/omnivoice/american_female-4.wav) |
| american_male | [play](samples/omnivoice/american_male-1.wav) | [play](samples/omnivoice/american_male-2.wav) | [play](samples/omnivoice/american_male-3.wav) | [play](samples/omnivoice/american_male-4.wav) |

## Other models on the same box

Benchmarked on the same RTX 3060 12 GB and Ryzen 5 8500G machine. Each row identifies the configuration used.

### LLMs

| Model | Scope / Config | Speed | Memory | Quality / Notes | License | Raw data |
|---|---|---|---|---|---|---|
| [Qwen4-35B-A3B (UD-IQ4_XS + MoE Cache + MTP)](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | UD-IQ4_XS (20.5 GB model+MTP + 11.5 GB SSD engram), 32K ctx (q8_0 KV, ncmoe=40) | No-cache 37.5-39.5 tok/s; 7.5G cache 45.7-54.2 tok/s; 7G cache+MTP n1 53.5 code (+35.7%), 59.0 JSON (+56.5%), 63.5 math (+69.2%), 64.1 sales, 46.5 needle; n2 65.1 math (+73.4%) | 2,955 MiB VRAM (no-cache) / 10,719 MiB (7.5G cache) / 11,029 MiB peak (7G+MTP); ~18.3 GiB mmap container (27 GiB free) | Passes TTLCache, strict JSON, Simon factoring math, get_repair_quote tool, 3-turn sales ($228 sum), 11.9K needle (Cobalt-Falcon-492) | Apache-2.0 | [json](other-models/qwen4-35b-a3b.json) |
| [Ternary-Bonsai-2.5-27B (PTQ1_0 + MTP)](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF) | PTQ1_0 5.8 GB + MTP, 64K ctx (q8_0 KV) | MTP OFF 41.7-46.9 tok/s; MTP ON 75.7-77.8 tok/s (1.62-1.87x; 100.1 tok/s tool call) | 9,231 MiB peak VRAM; 683 MiB RAM | Passes LRU coding test, math (28), tool call, 8K & 23K needle (Cobalt-Falcon-492) | Apache-2.0 | [json](other-models/bonsai.json) |
| [MiniCPM5-15B-A2.5B (Q4_K_M + DSpark)](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF) | Q4_K_M (8.5 GiB) + DSpark BF16 (823 MiB), 32K ctx (q8_0 KV) | OFF 121.7-129.4 tok/s (9.5K needle 77.7); n-max 3: 171.4 code (+38.3%), 181.1 JSON (+39.9%), 141.6 math (+11.5%); n-max 7: 189.0 code (+52.4%), 215.7 JSON (+66.6%) | 10,981 MiB peak VRAM (9,363 MiB OFF); 410 MiB RAM | Passes TTL LRU code, JSON, thinking Diophantine math, tool call, 3-turn tele-sales, 9.5K needle (Cobalt-Falcon-492) | Apache-2.0 | [json](other-models/minicpm5.json) |
| [Nanbeige4.3-3B (Q4_K_M)](https://huggingface.co/Nanbeige/Nanbeige4.3-3B) | Official Q4_K_M (2.60 GiB), Ryzen 5 8500G CPU (6 threads), 16K ctx (q5_1 KV) | 12.24 tok/s warm median (12.23–12.24); 1.9K prompt prefill 16.0 tok/s | 5,169 MiB peak process RSS, CPU only | 3/6 checks. Passed TTL/LRU code, tool call, 3-turn telesales. Missed strict JSON, Diophantine math, exact-format context retrieval. Retrieved the correct code with extra text. Schema-constrained JSON passed. | Apache-2.0 | [json](other-models/nanbeige43-3b.json) |
| [LFM3-1.7B-Looped (Q8_0 + DSpark)](https://huggingface.co/vaultpls/LFM3-1.7B-Looped) | Q8_0 (2.11 GB) + DSpark Q8_0 (0.35 GB), 128K ctx | DSpark OFF 125.0-134.7 tok/s; n-max 4: 186.7 prose (+38.6%), 379.0 JSON (+182.0%), 361.6 arith (+168.6%); n-max 6: 400.1 JSON (+197.7%) | 5,313 MiB peak VRAM (4,133 MiB OFF); 622 MiB RAM | Base checkpoint; passes 8K needle (Cobalt-Falcon-492) & arithmetic (41+37=78); missed 5-shot ARC gravity | LFM 1.0 (other) | [json](other-models/lfm3-loop.json) |
| [KLM-1.6-Chat (99M)](https://huggingface.co/MinimaLabs/KLM-1.6-Chat) | 99M PyTorch GPU & CPU (4t) | GPU 32.0-47.0 tok/s (no-think 26.1-37.6); CPU 23.2 tok/s | 2,616 MiB peak VRAM (500 MiB loaded); 1,447 MiB RAM | Failed 7-turn tele-sales roleplay (repeats Turn-1 intro, hallucinates $20-$50 battery); valid tool JSON | Apache-2.0 | [json](other-models/klm.json) |

### Vision-language models

**Molmo3-4B is the default for this RTX 3060.** Both 4-bit variants passed the nine scored smoke tests. 4B was faster on all four warm comparisons and had 2.37 GiB less peak MLX allocation. The 8B run fit, with about 0.5 GiB of VRAM headroom at its sampled peak.

| Model | Scope / Config | Speed | Memory | Quality / Notes | License | Raw data |
|---|---|---|---|---|---|---|
| [Molmo3-4B](https://huggingface.co/allenai/Molmo3-4B) | MLX affine 4-bit, CUDA, batch 1, max 8 image crops | 0.68 s OCR, 1.65 s 8-frame track, 4.50 s 24-frame track (warm medians) | 3.70 GiB loaded, 7.47 GiB peak allocated | 9/9 scored checks, structured 3D box, mask IoU 0.959, 24/24 frames tracked, [grounding preview](other-models/molmo3-grounding.png) | Apache-2.0 | [json](other-models/molmo3.json) |
| [Molmo3-8B](https://huggingface.co/allenai/Molmo3-8B) | MLX affine 4-bit, CUDA, batch 1, max 8 image crops | 0.97 s OCR, 2.34 s 8-frame track, 6.21 s 24-frame track (warm medians) | 6.06 GiB loaded, 9.83 GiB peak allocated | 9/9 scored checks, structured 3D box, mask IoU 0.960, 24/24 frames tracked | Apache-2.0 | [json](other-models/molmo3.json) |

### Speech-to-Text (STT / ASR)

| Model | Scope / Config | Speed | Memory | Quality / Notes | License | Raw data |
|---|---|---|---|---|---|---|
| [GigaAM-v4 (238M RNN-T)](https://huggingface.co/ai-sage/GigaAM-v4) | 238M RNN-T, GPU & CPU (4t), EN ASR + punctuation | GPU 69.6x RTFx single (42.9x across 112 clips; 185-233x longform); CPU 18.8x RTFx | 1,114 MiB VRAM single (2,026 MiB peak longform); 2,142 MiB GPU RAM / 2,594 MiB CPU RAM | 0.21% e2e WER (4/1,876 errors across 112 TTS clips); accurate tele-sales transcripts | MIT | [json](other-models/gigaam.json) |

### Embeddings

| Model | Scope / Config | Speed | Memory | Quality / Notes | License | Raw data |
|---|---|---|---|---|---|---|
| [all-MiniLM-L6-v2 (22.7M)](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | 384-dim, GPU fp32/fp16 + CPU PyTorch & ONNX fp32/int8 (AVX512-VNNI) | CPU ONNX int8 0.98 ms b1 (1,022/s) / 1,195/s b32; GPU fp16 1.47 ms med b1 / 11,263/s b128 | 249 MiB VRAM (GPU fp16); 884 MiB RAM (ONNX int8) | 9/10 Top-1 retrieval (0.9333 MRR fp32, 0.9200 int8); 0.9928 mean cos vs fp32 (10/10 agreement) | Apache-2.0 | [json](other-models/minilm.json) |

### Full-Duplex Audio Control

| Model | Scope / Config | Speed | Memory | Quality / Notes | License | Raw data |
|---|---|---|---|---|---|---|
| [duplex-v0 (38.7M enc + 89M ctrl)](https://huggingface.co/RightNowAI/duplex-v0) | Controller + student encoder only (full agent needs external 67 GB Step-Audio-R1.1) | GPU 9.14 ms/frame (8.8 sessions); CPU 26.54 ms/frame (3.0 sessions) | 970 MiB VRAM; 1,305 MiB RAM | Passed test_streaming & test_listen_think; caught barge-in STOP=1.0 at 800 ms; silent WAIT=1.0 | Apache-2.0 | [json](other-models/duplex-v0.json) |

## Live page

Put `TTS_BOX=user@host` in `.env`, then run `./tts`. It opens http://localhost:8997 through an SSH tunnel. `./tts off` stops it.
Nothing starts by itself: no model runs on the box until you ask, and nothing comes back after a reboot.
Audio8 is a separate service and is off by default, so its button works only while you have started it.

## On the box

Everything lives in `~/tts-lab`. `app/lab.sh build`, `fetch ID`, `env ID`, `sample ID`, `bench ID`, `up`, `down`.
Models run in Docker with no network. To remove all of it: `app/lab.sh down`, `docker rmi tts-lab:1`, `rm -rf ~/tts-lab`.
