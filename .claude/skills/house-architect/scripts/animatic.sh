#!/usr/bin/env bash
# Build a cheap preview film from keyframe pairs (<shot>__start.png -> <shot>__end.png),
# so the shot order and pacing can be approved before spending Higgsfield credits.
#   animatic.sh <keyframes_dir> <out.mp4> [seconds_per_shot=4]
set -euo pipefail
dir="$1"; out="$2"; secs="${3:-4}"
here="$(cd "$(dirname "$0")" && pwd)"
tmp="$(mktemp -d)"
clips=()
for start in "$dir"/*__start.png; do
  [ -e "$start" ] || { echo "no *__start.png in $dir"; exit 1; }
  shot="$(basename "$start" __start.png)"
  end="$dir/${shot}__end.png"
  [ -e "$end" ] || { echo "skip $shot (no end frame)"; continue; }
  fade=$(python3 -c "print(max(0.5, $secs - 1.0))")
  ffmpeg -y -loglevel error \
    -loop 1 -t "$secs" -i "$start" -loop 1 -t "$secs" -i "$end" \
    -filter_complex "[0:v]scale=1920:1080,setsar=1,fps=30[a];[1:v]scale=1920:1080,setsar=1,fps=30[b];[a][b]xfade=transition=fade:duration=$fade:offset=0.5,format=yuv420p" \
    -t "$secs" -c:v libx264 -crf 18 "$tmp/$shot.mp4"
  clips+=("$tmp/$shot.mp4")
  echo "[shot] $shot"
done
python3 "$here/stitch.py" --out "$out" --xfade 0.4 "${clips[@]}"
