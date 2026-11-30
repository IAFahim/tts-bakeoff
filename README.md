# TTS bake-off

The same four sentences spoken by each small text-to-speech model, on one Linux box with an RTX 3060 12 GB.
Nobody has judged the sound yet: listen and decide.

## Sentences

1. Hello! This is a test of a small speech model running on our own machine at home.
2. The meeting moved to 3:30 pm on March 14th, so we have about 45 minutes left.
3. Wait, are you serious? I really thought you had forgotten my birthday!
4. The rain stopped just before sunrise, and for a long while nobody in the old house wanted to say a word.

## Results

Time is the best of three warm runs of sentence 1. Load is the time to start the model. CPU models use 4 threads, inside a 6-core container.

| Model | Status | Memory | Load | Time | Weights | License |
|---|---|---|---|---|---|---|
| [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) | not run yet | | | | | Apache-2.0 |
| [Paradee 8M v1.3](https://huggingface.co/sahilmahendrakar/Paradee-8M-v1.3) | not run yet | | | | | Apache-2.0 |
| [Ming 3.0 TTS 0.5B](https://huggingface.co/inclusionAI/Ming-3.0-tts-0.5B) | not run yet | | | | | MIT |
| [Pocket TTS](https://huggingface.co/kyutai/pocket-tts) | skipped: Gated: Hugging Face asks you to accept terms first. | | | | | CC-BY-4.0 |
| [Phonon 40M](https://huggingface.co/gradium/phonon-40m-en) | skipped: Gated: Hugging Face asks you to accept terms first. | | | | | CC-BY-NC-4.0 (non-commercial) |
| [Audio8 TTS Realistic (the running service)](https://huggingface.co/Edge0/Audio8-TTS-Realistic-Air) | not run yet | | | | | Apache-2.0 |
| [tiny-voca 4.5M](https://huggingface.co/n4ze3m/tiny-voca) | not run yet | | | | | Apache-2.0 |
| [Inflect Micro v3](https://huggingface.co/owensong/Inflect-Micro-v3) | not run yet | | | | | Apache-2.0 |
| [nano-edge-tts standalone](https://huggingface.co/drmhse/nano-edge-tts-standalone) | not run yet | | | | | Apache-2.0 |
| [Phonon 31M](https://huggingface.co/gradium/phonon-31m-en) | not run yet | | | | | Apache-2.0 |
| [Inflect Mini v3](https://huggingface.co/owensong/Inflect-Mini-v3) | not run yet | | | | | Apache-2.0 |

## Listen


## Live page

Put `TTS_BOX=user@host` in `.env`, then run `./tts`. It opens http://localhost:8997 through an SSH tunnel. `./tts off` stops it.

## On the box

Everything lives in `~/tts-lab`. `app/lab.sh build`, `fetch ID`, `env ID`, `sample ID`, `up`, `down`.
Models run in Docker with no network. To remove all of it: `app/lab.sh down`, `docker rmi tts-lab:1`, `rm -rf ~/tts-lab`.
