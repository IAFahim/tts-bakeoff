set -e
. /lab/app/setup/common.sh
venv kokoro
add kokoro torch==2.6.0
add kokoro kokoro==0.9.4 torch==2.6.0 "en_core_web_sm@https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
