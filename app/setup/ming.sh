set -e
. /lab/app/setup/common.sh
source_at ming inclusionAI/Ming-3.0-tts c88c023ea6ccc08fd1e7a1d289cb6246c21deff1
venv ming
add ming torch==2.6.0 torchaudio==2.6.0
add ming -r /lab/src/ming/requirements.txt torch==2.6.0 torchaudio==2.6.0
