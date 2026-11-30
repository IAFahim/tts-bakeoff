#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
. ./.env
for id in "$@"; do
  rm -rf "samples/$id"
  ssh "$TTS_BOX" "tar -C tts-lab/out/samples -cf - $id" | tar -C samples -xf -
done
python3 -I report.py
git add -A
git commit -q -m "Add samples: $*" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -q origin main
echo "pushed $*"
