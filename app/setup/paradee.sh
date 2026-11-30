set -e
. /lab/app/setup/common.sh
source_at paradee sahilmahendrakar/paradee 2de547e45da92840a636c499eb0782e988be1e47
venv paradee
add paradee /lab/src/paradee "en_core_web_sm@https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
