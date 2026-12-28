#!/usr/bin/env bash
# Refresh FPL data and rebuild index.html
set -euo pipefail
cd "$(dirname "$0")"
"${FPLAGENT:-$HOME/fplagent}/.venv/bin/python" build_data.py
python3 - <<'P'
t=open('template.html').read(); d=open('data.json').read()
open('index.html','w').write(t.replace('/*DATA*/',d,1))
P
