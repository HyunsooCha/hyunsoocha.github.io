#!/bin/sh
# Make the homepage teaser of one paper: media/<id>.webp and, with a video, media/<id>.mp4.
# Usage: scripts/teaser.sh <id> <image> [video]
# Prints the image_height value for _data/publications.yml.
set -e
cd "$(dirname "$0")/.."
cwebp -quiet -q 78 -m 6 -resize 720 0 "$2" -o "media/$1.webp"
[ -z "$3" ] || ffmpeg -v error -y -i "$3" -an -vf "scale=560:-2" -c:v libx264 -preset slower -crf 28 -pix_fmt yuv420p -movflags +faststart "media/$1.mp4"
echo "$1 image_height: $(sips -g pixelHeight "media/$1.webp" | awk '/pixelHeight/{print $2}')"
