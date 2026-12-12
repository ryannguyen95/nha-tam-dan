#!/usr/bin/env bash
# Check the tools the house-architect skill needs. Prints one line per tool.
ok=1
check() {
  if command -v "$1" >/dev/null 2>&1; then
    printf '✅ %-14s %s\n' "$1" "$($2 2>/dev/null | head -1)"
  else
    printf '❌ %-14s missing — %s\n' "$1" "$3"; ok=0
  fi
}
check blender      "blender --version"        "brew install --cask blender"
check ffmpeg       "ffmpeg -version"          "brew install ffmpeg"
check rsvg-convert "rsvg-convert --version"   "brew install librsvg"
check magick       "magick --version"         "brew install imagemagick"
check python3      "python3 --version"        "install Python 3"
[ "$ok" = 1 ] && echo "All tools present." || { echo "Install the missing tools first."; exit 1; }
