set -e
. /lab/app/setup/common.sh
venv inflect_mini
cd /lab/models/inflect_mini/core
add inflect_mini --index-strategy unsafe-best-match -r requirements-cpu.txt
