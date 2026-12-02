set -e
. /lab/app/setup/common.sh
venv reverb
torch_gpu reverb
add reverb torchaudio==2.9.1+cu128 --index-url "$CUDA_INDEX"
add reverb reverb-tts==1.0.1
