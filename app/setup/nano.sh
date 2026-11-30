set -e
. /lab/app/setup/common.sh
venv nano
add nano torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
add nano torch==2.6.0 numpy safetensors huggingface-hub
