export UV_HTTP_TIMEOUT=600
venv() { rm -rf "/lab/venvs/$1"; uv venv -q --python 3.12 "/lab/venvs/$1"; }
add() { name="$1"; shift; uv pip install -q --python "/lab/venvs/$name" "$@"; }
source_at() {
  [ -d "/lab/src/$1/.git" ] || git init -q "/lab/src/$1"
  git -C "/lab/src/$1" fetch -q --depth 1 "https://github.com/$2.git" "$3"
  git -C "/lab/src/$1" checkout -q --detach FETCH_HEAD
}
