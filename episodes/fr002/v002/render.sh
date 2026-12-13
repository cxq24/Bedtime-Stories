#!/usr/bin/env bash
# Run from repository root after installing the locked dependencies.
set -euo pipefail
P=episodes/fr002/v002
D=Outputs/2026-12-14/fr002-v002
T="${1:-$(mktemp -d)}"
mkdir -p "$T" "$D"
PY=${PYTHON:-.venv/bin/python}
"$PY" "$P/voice.py"
"$PY" local/picturebook/bubbles.py "$P" "$T/frlayers"
if [ "${USE_EXISTING_BASE:-0}" != 1 ]; then
    "$PY" local/picturebook/motion.py "$P" "$T/frbase.mp4"
fi
ffmpeg -v error -y -i "$T/frbase.mp4" -i "$P/audio/dialogue.flac" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart "$D/FR002_v002_clean.mp4"
ffmpeg -v error -y -i "$D/FR002_v002_clean.mp4" -f concat -safe 0 -i "$T/frlayers/list.txt" -filter_complex '[0:v][1:v]overlay=0:0:format=yuv420:eof_action=repeat[burn]' -map '[burn]' -map 0:a -c:a copy -c:v libx264 -threads 2 -preset veryfast -crf 19 -pix_fmt yuv420p -movflags +faststart "$D/FR002_v002.mp4"

"$PY" "$P/review.py" "$T/frlayers"
"$PY" "$P/listen.py"
ffmpeg -y -v error -i "$D/FR002_v002.mp4" -vf scale=540:960:flags=lanczos -threads 2 -preset veryfast -crf 23 -c:a aac -b:a 96k -movflags +faststart "$D/watch.mp4"
