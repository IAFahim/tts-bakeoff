set -e
. /lab/app/setup/common.sh
venv inflect_micro
cd /lab/models/inflect_micro
add inflect_micro --index-strategy unsafe-best-match -r requirements-cpu.txt
