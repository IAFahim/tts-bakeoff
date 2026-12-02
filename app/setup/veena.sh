set -e
. /lab/app/setup/common.sh
venv veena
torch_gpu veena
add veena transformers==4.52.4 accelerate==1.16.0 safetensors snac==1.2.1 numpy
