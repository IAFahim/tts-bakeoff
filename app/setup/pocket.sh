set -e
. /lab/app/setup/common.sh
venv pocket
torch_gpu pocket
add pocket pocket-tts==4.0.1
