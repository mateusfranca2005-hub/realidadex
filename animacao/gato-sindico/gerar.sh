#!/usr/bin/env bash
# Gera o video completo. Uso: ./gerar.sh [saida.mp4]
set -euo pipefail
OUT=$(realpath -m "${1:-$(dirname "$0")/../../videos/gato-sindico.mp4}")
cd "$(dirname "$0")"
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
python3 timeline.py >/dev/null
rm -rf fr; mkdir fr
N=$(node -p "Math.floor(require('./tl.js').total*30)"); Q=$((N/4+1)); pids=()
for k in 0 1 2 3; do F=$(((k+1)*Q)); [ $F -gt $N ] && F=$N; node render.js r $((k*Q)) $F & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
mkdir -p "$(dirname "$OUT")"
ffmpeg -v error -y -framerate 30 -i fr/%05d.jpg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 \
  -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
rm -rf fr; echo "Pronto: $OUT"
