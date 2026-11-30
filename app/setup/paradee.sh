set -e
. /lab/app/setup/common.sh
source_at paradee sahilmahendrakar/paradee 2de547e45da92840a636c499eb0782e988be1e47
venv paradee
add paradee /lab/src/paradee "$SPACY_MODEL"
uv pip uninstall -q --python /lab/venvs/paradee onnxruntime
onnx_gpu paradee
