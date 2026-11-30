FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git python3 ffmpeg libsndfile1 espeak-ng libespeak-ng1 libgomp1 build-essential && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.11.21 /uv /usr/local/bin/uv
ENV HOME=/tmp UV_PYTHON_INSTALL_DIR=/lab/python UV_CACHE_DIR=/lab/cache/uv PYTHONDONTWRITEBYTECODE=1
