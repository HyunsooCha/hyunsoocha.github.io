#!/bin/sh
# Prepare one video for a project page. Keeps the resolution and drops the sound.
# Usage: scripts/project_video.sh <original video> <output path without extension> [H.264 extension, default mp4]
# Writes <output>.av1.mp4 (first choice), <output>.<extension> (H.264 fallback) and <output>.webp (first frame).
set -e
t=$(mktemp -d)
ffmpeg -v error -y -i "$1" -an -c:v libsvtav1 -preset 4 -crf 38 -g 150 -pix_fmt yuv420p10le -movflags +faststart "$t/a.mp4" 2>/dev/null
ffmpeg -v error -y -i "$1" -an -c:v libx264 -preset slower -crf 26 -pix_fmt yuv420p -movflags +faststart "$t/h.mp4"
ffmpeg -v error -y -i "$1" -frames:v 1 "$t/p.png"
w=$(sips -g pixelWidth "$t/p.png" | awk '/pixelWidth/{print $2}')
[ "$w" -le 1280 ] || w=1280
cwebp -quiet -q 72 -m 6 -resize "$w" 0 "$t/p.png" -o "$2.webp"
mv "$t/a.mp4" "$2.av1.mp4"
mv "$t/h.mp4" "$2.${3:-mp4}"
rm -r "$t"
