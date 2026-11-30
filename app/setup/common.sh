export UV_HTTP_TIMEOUT=600
CUDA_INDEX=https://download.pytorch.org/whl/cu128
SPACY_MODEL=en_core_web_sm@https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
venv() { rm -rf "/lab/venvs/$1"; uv venv -q --python 3.12 "/lab/venvs/$1"; }
add() { name="$1"; shift; uv pip install -q --python "/lab/venvs/$name" "$@"; }
torch_gpu() { add "$1" torch==2.9.1+cu128 --index-url "$CUDA_INDEX"; }
onnx_gpu() {
  add "$1" nvidia-cuda-runtime-cu12==12.8.90 nvidia-cuda-nvrtc-cu12==12.8.93 nvidia-cublas-cu12==12.8.4.1 \
    nvidia-cufft-cu12==11.3.3.83 nvidia-curand-cu12==10.3.9.90 nvidia-cudnn-cu12==9.10.2.21 nvidia-nvjitlink-cu12==12.8.93 --index-url "$CUDA_INDEX"
  add "$1" onnxruntime-gpu==1.23.2
}
source_at() {
  [ -d "/lab/src/$1/.git" ] || git init -q "/lab/src/$1"
  git -C "/lab/src/$1" fetch -q --depth 1 "https://github.com/$2.git" "$3"
  git -C "/lab/src/$1" checkout -q --detach FETCH_HEAD
}
