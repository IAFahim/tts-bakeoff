set -e
uv venv -q --python 3.12 /lab/venvs/tools
uv pip install -q --python /lab/venvs/tools huggingface-hub==0.36.2
