#!/usr/bin/env bash
# AI Look Remover launcher for macOS / Linux.  Usage: ./start.sh [video.mp4]
cd "$(dirname "$0")"
PORT=8777
URL="http://127.0.0.1:$PORT/"
command -v ffmpeg >/dev/null || echo "[!] ffmpeg not found - the page works, but Export needs it (brew install ffmpeg / apt install ffmpeg)."
PY=$(command -v python3 || command -v python) || { echo "[!] Python 3 not found."; exit 1; }
( sleep 2; (command -v open >/dev/null && open "$URL") || xdg-open "$URL" >/dev/null 2>&1 ) &
if [ -n "$1" ]; then exec "$PY" server.py --port $PORT --src "$1"; else exec "$PY" server.py --port $PORT; fi
