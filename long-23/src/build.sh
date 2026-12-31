#!/usr/bin/env bash
# usage: GEN=dir build.sh frames | build.sh en (only the pieces with the counting fingers, for the English words) | build.sh join      (finished pieces in build/f are kept, so a stopped render goes on where it was)
set -euo pipefail; cd "$(dirname "$0")/.."; K=96; mkdir -p build/f out; F=$(python3 -c "import json;print(round(json.load(open('config/times.json'))['T']*24))")
if [ "$1" = frames ]; then seq 0 $K $((F-1)) | xargs -P "$(nproc)" -I{} bash -c 'o=build/f/$(printf %05d {}).mp4; [ -f $o ] && exit 0; e=$(({}+'$K')); [ $e -gt '$F' ] && e='$F'; OMP_NUM_THREADS=1 OPENCV_NUM_THREADS=1 python3 src/render.py build/f/tmp_{}.mp4 {} $e && mv build/f/tmp_{}.mp4 $o'
elif [ "$1" = join ]; then V=${2:-film_v}; for x in build/f/[0-9]*.mp4; do e=build/fe/$(basename $x); [ "$V" = film_v_en ] && [ -f $e ] && x=$e; echo "file '$PWD/$x'"; done > build/list_$V.txt; ffmpeg -v error -y -f concat -safe 0 -i build/list_$V.txt -an -c:v libx264 -crf 20 -maxrate 5000k -bufsize 9000k -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -x264-params keyint=48 build/tmp_$V.mp4; mv build/tmp_$V.mp4 build/$V.mp4; ffprobe -v error -count_packets -show_entries stream=nb_read_packets,width,height:format=duration,size -of compact build/$V.mp4; echo expected $F; fi
if [ "$1" = en ]; then mkdir -p build/fe; TAP=en python3 -c "
import json;S=json.load(open('config/times.json'))['S'];K=96
for a,b in ((S['s039']-1,S['s041']+.5),(S['s058']-.5,S['s059']+.5)):
    for c in range(int(a*24)//K*K,int(b*24)+1,K): print(c)" | xargs -P "$(nproc)" -I{} bash -c 'o=build/fe/$(printf %05d {}).mp4; [ -f $o ] && exit 0; TAP=en OMP_NUM_THREADS=1 python3 src/render.py build/fe/tmp_{}.mp4 {} $(({}+96)) && mv build/fe/tmp_{}.mp4 $o'; ls build/fe; fi
