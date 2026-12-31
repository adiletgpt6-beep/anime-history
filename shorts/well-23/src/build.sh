#!/usr/bin/env bash
# usage: GEN=dir SND=dir build.sh frames SHORT | build.sh join SHORT   (picture once, then one file per voice)
set -euo pipefail; cd "$(dirname "$0")/.."; N=$2; K=48; mkdir -p build/f$N out; F=$(python3 -c "import json;print(round(json.load(open('config/times.json'))['$N']['T']*24))")
if [ "$1" = frames ]; then seq 0 $K $((F-1)) | xargs -P "$(nproc)" -I{} bash -c 'o=build/f'$N'/$(printf %04d {}).mp4; [ -f $o ] && exit 0; e=$(({}+'$K')); [ $e -gt '$F' ] && e='$F'; OMP_NUM_THREADS=1 python3 src/render.py '$N' build/f'$N'/tmp_{}.mp4 {} $e && mv build/f'$N'/tmp_{}.mp4 $o'
else ls build/f$N/[0-9]*.mp4 | sort | sed "s#^#file '$PWD/#;s#\$#'#" > build/list$N.txt
ffmpeg -v error -y -f concat -safe 0 -i build/list$N.txt -c:v libx264 -crf 18 -maxrate 9000k -bufsize 14000k -preset slow -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an build/v$N.mp4; python3 src/mix.py $N alex alexen; for L in alex alexen; do bash src/mux1.sh $N $L; done; ffprobe -v error -count_frames -show_entries stream=nb_read_frames,width,height:format=duration,size -of compact out/Short-23.$N-alex.mp4; echo expected $F; fi
