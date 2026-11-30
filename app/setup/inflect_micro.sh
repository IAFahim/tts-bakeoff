set -e
. /lab/app/setup/common.sh
venv inflect_micro
torch_gpu inflect_micro
cd /lab/models/inflect_micro
add inflect_micro --find-links vendor -r requirements.txt
