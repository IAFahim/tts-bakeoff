set -e
. /lab/app/setup/common.sh
venv emotion2vec
torch_gpu emotion2vec
add emotion2vec torchaudio==2.9.1+cu128 --no-deps --index-url "$CUDA_INDEX"
add emotion2vec funasr==1.4.29 soundfile
