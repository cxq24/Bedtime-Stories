#!/usr/bin/env bash
set -euo pipefail
P=episodes/wmw010/v004
PY=${PYTHON:-.venv/bin/python}
# Uses cached original takes. Only changed TTS/voice settings trigger a request.
"$PY" "$P/voice.py"
"$PY" "$P/rigs.py"
"$PY" "$P/captions.py"
"$PY" local/picturebook/gate.py "$P"
"$PY" "$P/render.py"
"$PY" "$P/cover.py"
"$PY" "$P/deliver.py"
