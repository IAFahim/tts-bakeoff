#!/usr/bin/env bash
set -euo pipefail
LAB="${LAB:-$HOME/tts-lab}"
IMAGE=tts-lab:1
LIMITS=(--cpus 6 --memory 12g --cpu-shares 256 --cap-drop ALL --security-opt no-new-privileges --user 1000:100)
GPU=(--device nvidia.com/gpu=all)
SEALED=(--network none
  -v "$LAB/app:/lab/app:ro" -v "$LAB/models:/lab/models:ro" -v "$LAB/venvs:/lab/venvs:ro"
  -v "$LAB/python:/lab/python:ro" -v "$LAB/src:/lab/src:ro" -v "$LAB/out:/lab/out" -v "$LAB/run:/lab/run"
  -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1)

mkdir -p "$LAB"/{app,models,venvs,python,src,out,run,cache}

online() { docker run --rm "${LIMITS[@]}" -v "$LAB:/lab" "$IMAGE" "$@"; }
ci_busy() { docker top ci -eo args 2>/dev/null | grep -c 'Runner[.]Worker' || true; }
running() { [ "$(docker inspect -f '{{.State.Running}}' "$1" 2>/dev/null || echo false)" = true ]; }

relay_up() {
  running tts-relay && return
  docker rm -f tts-relay >/dev/null 2>&1 || true
  docker run -d --name tts-relay --restart unless-stopped --network host \
    --cpus 1 --memory 512m --cap-drop ALL --security-opt no-new-privileges --user 1000:100 \
    -v "$LAB/app:/lab/app:ro" -v "$LAB/run:/lab/run" "$IMAGE" python3 /lab/app/relay.py >/dev/null
}

case "${1:-}" in
  build) docker build -t "$IMAGE" "$LAB" ;;
  fetch)
    online sh -c '[ -x /lab/venvs/tools/bin/python ] || sh /lab/app/setup/tools.sh'
    online /lab/venvs/tools/bin/python /lab/app/fetch.py "$2" ;;
  env) online sh "/lab/app/setup/$2.sh" ;;
  sample)
    relay_up
    docker run --rm --name "tts-sample-$2" "${LIMITS[@]}" "${GPU[@]}" "${SEALED[@]}" -e CI_BUSY="$(ci_busy)" \
      "$IMAGE" python3 /lab/app/sample.py "$2" ;;
  up)
    relay_up
    if ! running tts-web; then
      docker rm -f tts-web >/dev/null 2>&1 || true
      docker run -d --name tts-web --restart unless-stopped "${LIMITS[@]}" "${GPU[@]}" "${SEALED[@]}" \
        "$IMAGE" python3 /lab/app/server.py >/dev/null
    fi
    echo up ;;
  down) docker rm -f tts-web tts-relay >/dev/null 2>&1 || true; echo down ;;
  *) echo "lab.sh build | fetch ID | env ID | sample ID | up | down"; exit 2 ;;
esac
