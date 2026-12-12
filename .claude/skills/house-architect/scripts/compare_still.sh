#!/usr/bin/env bash
# Side-by-side check: Blender view (left) | AI still (right), same height, plus a 2x2 zoom of
# the AI still's four quadrants for close inspection.
# Usage: compare_still.sh <blender.png> <ai-still.png> <out-prefix>
set -euo pipefail
b="$1"; a="$2"; o="$3"
ffmpeg -loglevel error -y -i "$b" -i "$a" -filter_complex \
  "[0:v]scale=-2:756[l];[1:v]scale=-2:756[r];[l][r]hstack=2" -frames:v 1 "${o}-compare.png"
W=$(magick identify -format %w "$a"); H=$(magick identify -format %h "$a")
for q in tl:0:0 tr:$((W/2)):0 bl:0:$((H/2)) br:$((W/2)):$((H/2)); do
  IFS=: read n x y <<<"$q"
  magick "$a" -crop "$((W/2))x$((H/2))+${x}+${y}" +repage -resize 200% "${o}-zoom-${n}.png"
done
echo "${o}-compare.png ${o}-zoom-{tl,tr,bl,br}.png"
