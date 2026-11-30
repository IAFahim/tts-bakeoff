set -e
. /lab/app/setup/common.sh
source_at ming inclusionAI/Ming-3.0-tts c88c023ea6ccc08fd1e7a1d289cb6246c21deff1
venv ming
torch_gpu ming
add ming torchaudio==2.9.1+cu128 --no-deps --index-url "$CUDA_INDEX"
grep -vE '^torch(audio)?==' /lab/src/ming/requirements.txt > /tmp/ming.txt
add ming -r /tmp/ming.txt
