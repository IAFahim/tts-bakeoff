set -e
. /lab/app/setup/common.sh
source_at dizione n4ze3m/dizione 8cd889e4de7be6bd1dd2e6891344a0729fa14dd4
venv tinyvoca
add tinyvoca /lab/src/dizione
onnx_gpu tinyvoca
