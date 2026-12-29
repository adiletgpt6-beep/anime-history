#!/usr/bin/env bash
# usage: GEN=dir build.sh frames | build.sh join      (finished pieces in build/f are kept, so a stopped render goes on where it was)
set -euo pipefail; cd "$(dirname "$0")/.."; K=96; mkdir -p build/f out; F=$(python3 -c "import json;print(round(json.load(open('config/times.json'))['T']*24))")
if [ "$1" = frames ]; then seq 0 $K $((F-1)) | xargs -P "$(nproc)" -I{} bash -c 'o=build/f/$(printf %05d {}).mp4; [ -f $o ] && exit 0; e=$(({}+'$K')); [ $e -gt '$F' ] && e='$F'; OMP_NUM_THREADS=1 OPENCV_NUM_THREADS=1 python3 src/render.py build/f/tmp_{}.mp4 {} $e && mv build/f/tmp_{}.mp4 $o'
else ls build/f/[0-9]*.mp4 | sort | sed "s#^#file '$PWD/#;s#\$#'#" > build/list.txt; ffmpeg -v error -y -f concat -safe 0 -i build/list.txt -c copy -an build/film_v.mp4; ffprobe -v error -count_packets -show_entries stream=nb_read_packets,width,height:format=duration,size -of compact build/film_v.mp4; echo expected $F; fi
