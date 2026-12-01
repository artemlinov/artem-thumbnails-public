#!/bin/sh
# Kept so older notes and scripts still work: the runner is engine/ps.py (Mac and Windows), which also tells the
# script where this folder, the photo library and the video folders are.
#   engine/ps.sh path/to/script.jsx
HERE="$(cd "$(dirname "$0")" && pwd)"
PY="$HERE/../.venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3 || command -v python)"
exec "$PY" "$HERE/ps.py" "$@"
