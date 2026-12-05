#!/usr/bin/env bash
set -euo pipefail
LAB="${LAB:-$HOME/tts-lab}"
IMAGE=tts-lab:1
TOKEN_DIR="$HOME/.config/tts-hf"
LIMITS=(--cpus 6 --memory 12g --cpu-shares 256 --cap-drop ALL --security-opt no-new-privileges --user 1000:100)
GPU=(--device nvidia.com/gpu=all)
OFFLINE=(
  -v "$LAB/app:/lab/app:ro" -v "$LAB/models:/lab/models:ro" -v "$LAB/venvs:/lab/venvs:ro"
  -v "$LAB/python:/lab/python:ro" -v "$LAB/src:/lab/src:ro" -v "$LAB/out:/lab/out" -v "$LAB/run:/lab/run"
  -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1)

mkdir -p "$LAB"/{app,models,venvs,python,src,out,run,cache}

online() { docker run --rm "${LIMITS[@]}" -v "$LAB:/lab" "$IMAGE" "$@"; }
ci_busy() { docker top ci -eo pid,args 2>/dev/null | grep -c 'Runner[.]Worker' || true; }
wait_for_ci() {
  for _ in $(seq 120); do
    [ "$(ci_busy)" = 0 ] && return
    echo "waiting: a CI job is running"
    sleep 30
  done
  echo "CI still busy after an hour; not running" >&2
  exit 3
}
running() { [ "$(docker inspect -f '{{.State.Running}}' "$1" 2>/dev/null || echo false)" = true ]; }

relay_up() {
  running tts-relay && return
  docker rm -f tts-relay >/dev/null 2>&1 || true
  docker run -d --name tts-relay --network host \
    --cpus 1 --memory 512m --cap-drop ALL --security-opt no-new-privileges --user 1000:100 \
    -v "$LAB/app:/lab/app:ro" -v "$LAB/run:/lab/run" "$IMAGE" python3 /lab/app/relay.py >/dev/null
}

case "${1:-}" in
  build) docker build -t "$IMAGE" "$LAB" ;;
  fetch)
    online sh -c '[ -x /lab/venvs/tools/bin/python ] || sh /lab/app/setup/tools.sh'
    mkdir -p -m 700 "$TOKEN_DIR"
    docker run --rm "${LIMITS[@]}" -v "$LAB:/lab" -v "$TOKEN_DIR:/hf:ro" -e HF_TOKEN_PATH=/hf/token \
      "$IMAGE" /lab/venvs/tools/bin/python /lab/app/fetch.py "$2" ;;
  login)
    mkdir -p -m 700 "$TOKEN_DIR"
    docker run --rm -it --cap-drop ALL --security-opt no-new-privileges --user 1000:100 \
      -v "$LAB/app:/lab/app:ro" -v "$LAB/venvs:/lab/venvs:ro" -v "$LAB/python:/lab/python:ro" -v "$TOKEN_DIR:/hf" -e HF_HOME=/hf \
      "$IMAGE" /lab/venvs/tools/bin/python /lab/app/login.py ;;
  logout) rm -f "$TOKEN_DIR/token" "$TOKEN_DIR/stored_tokens"; echo "token removed from the box" ;;
  llama)
    docker pull ghcr.io/ggml-org/llama.cpp:server-cuda
    rm -rf "$LAB/src/llamacpp"; mkdir -p "$LAB/src/llamacpp"
    id=$(docker create ghcr.io/ggml-org/llama.cpp:server-cuda)
    docker cp "$id:/app/." "$LAB/src/llamacpp/"
    for lib in $(docker run --rm --entrypoint sh ghcr.io/ggml-org/llama.cpp:server-cuda -c 'for f in $(ldd /app/libggml-cuda.so | grep -E "cudart|cublas|nccl" | cut -d" " -f3); do readlink -f "$f"; done'); do
      docker cp "$id:$lib" "$LAB/src/llamacpp/$(basename "$lib" | sed -E 's/(\.so\.[0-9]+)\..*/\1/')"
    done
    docker rm "$id" >/dev/null ;;
  env) online sh "/lab/app/setup/$2.sh" ;;
  sample|bench|listen)
    relay_up
    wait_for_ci
    docker run --rm --name "tts-$1-$2" --network none "${LIMITS[@]}" "${GPU[@]}" "${OFFLINE[@]}" -e CI_BUSY="$(ci_busy)" \
      "$IMAGE" python3 "/lab/app/$1.py" "$2" ;;
  heard)
    wait_for_ci
    docker run --rm --network none "${LIMITS[@]}" "${GPU[@]}" "${OFFLINE[@]}" "$IMAGE" /lab/venvs/ming/bin/python /lab/app/heard.py ;;
  showcase)
    shift
    wait_for_ci
    showcase_network=(--network none)
    showcase_python=python3
    if [[ "${1:-}" == --check ]]; then
      showcase_python=/lab/venvs/ming/bin/python
    elif [[ -n "${DRAMA3_URL:-}${AUDIO8_URL:-}" ]]; then
      showcase_network=(--network host -e DRAMA3_URL -e AUDIO8_URL)
    fi
    docker run --rm --name tts-showcase "${showcase_network[@]}" "${LIMITS[@]}" "${GPU[@]}" "${OFFLINE[@]}" \
      "$IMAGE" "$showcase_python" /lab/app/showcase.py "$@" ;;
  up)
    relay_up
    if ! running tts-web; then
      docker rm -f tts-web >/dev/null 2>&1 || true
      docker run -d --name tts-web --network none "${LIMITS[@]}" "${GPU[@]}" "${OFFLINE[@]}" \
        "$IMAGE" python3 /lab/app/server.py >/dev/null
    fi
    echo up ;;
  down) docker rm -f tts-web tts-relay >/dev/null 2>&1 || true; echo down ;;
  *) echo "lab.sh build | llama | login | logout | fetch ID | env ID | sample ID | bench ID | listen ID | heard | showcase [--check] [ID ...] | up | down"; exit 2 ;;
esac
