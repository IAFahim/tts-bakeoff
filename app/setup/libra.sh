set -e
. /lab/app/setup/common.sh
source_at libra ekambrar100/Libra-TTS 2642632179db91866041ba1a90d0988705217a09
venv libra
torch_gpu libra
add libra /lab/src/libra safetensors onnxruntime
