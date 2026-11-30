set -e
. /lab/app/setup/common.sh
venv kokoro
torch_gpu kokoro
add kokoro kokoro==0.9.4 "$SPACY_MODEL"
