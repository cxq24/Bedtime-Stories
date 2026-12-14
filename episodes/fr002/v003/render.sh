#!/usr/bin/env bash
# Run from repository root after installing the locked dependencies.
set -euo pipefail
P=episodes/fr002/v003
D=Outputs/2026-12-14/fr002-v003
T="${1:-$(mktemp -d)}"
mkdir -p "$T" "$D"
PY=${PYTHON:-.venv/bin/python}
"$PY" "$P/voice.py"
"$PY" local/picturebook/bubbles.py "$P" "$T/frlayers"
if [ "${USE_EXISTING_BASE:-0}" != 1 ]; then
    "$PY" local/picturebook/motion.py "$P" "$T/frbase.mp4"
fi
"$PY" "$P/action_insert.py"
ffmpeg -v error -y -i "$T/frbase.mp4" -i work/fr002-v003-action/FR002-action-clean.mp4 \
  -filter_complex "[0:v]trim=end_frame=600,setpts=PTS-STARTPTS[v0];[1:v]trim=end_frame=279,setpts=PTS-STARTPTS[v1];[1:v]trim=start_frame=279,setpts=PTS-STARTPTS[actend];[0:v]trim=start_frame=879:end_frame=884,setpts=PTS-STARTPTS[baseend];[actend][baseend]blend=all_expr='A*(1-min(N/4\\,1))+B*min(N/4\\,1)'[dissolve];[0:v]trim=start_frame=884,setpts=PTS-STARTPTS[v2];[v0][v1][dissolve][v2]concat=n=4:v=1:a=0[v]" \
  -map '[v]' -c:v libx264 -threads 2 -preset veryfast -crf 18 -pix_fmt yuv420p -movflags +faststart "$T/frbase-v003.mp4"
ffmpeg -v error -y -i "$T/frbase-v003.mp4" -i "$P/audio/dialogue.flac" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart "$D/FR002_v003_clean.mp4"
ffmpeg -v error -y -i "$D/FR002_v003_clean.mp4" -f concat -safe 0 -i "$T/frlayers/list.txt" -filter_complex '[0:v][1:v]overlay=0:0:format=yuv420:eof_action=repeat[burn]' -map '[burn]' -map 0:a -c:a copy -c:v libx264 -threads 2 -preset veryfast -crf 19 -pix_fmt yuv420p -movflags +faststart "$D/FR002_v003.mp4"

"$PY" "$P/review.py" "$T/frlayers"
"$PY" "$P/listen.py"
ffmpeg -y -v error -i "$D/FR002_v003.mp4" -vf scale=540:960:flags=lanczos -threads 2 -preset veryfast -crf 23 -c:a aac -b:a 96k -movflags +faststart "$D/watch.mp4"
