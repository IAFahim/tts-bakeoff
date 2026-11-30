set -e
. /lab/app/setup/common.sh
venv inflect_mini
torch_gpu inflect_mini
cd /lab/models/inflect_mini/core
add inflect_mini --find-links vendor -r requirements.txt
