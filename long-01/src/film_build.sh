#!/usr/bin/env bash
# usage: GEN=dir film_build.sh frames FROM TO | film_build.sh join LANG
# The whole film: chapter 1 = build/p (ch1_build.sh), chapters 2-3 = build/q (ch23_render.py, frames 960-4031), chapters 4-9 = build/r (ch49_render.py, frames 4032-end).
set -euo pipefail; cd "$(dirname "$0")/.."; K=96; mkdir -p build/q build/r out
if [ "$1" = frames ]; then
N=$(python3 -c "import json;print(round(json.load(open('config/times_ch49.json'))['T']*24))")
seq "$2" $K $(($3-1)) | xargs -P "$(nproc)" -I{} bash -c 'o=build/r/$(printf %05d {}).mp4; [ -f $o ] && exit 0; e=$(({}+'$K')); [ $e -gt '$N' ] && e='$N'; OMP_NUM_THREADS=1 python3 src/ch49_render.py build/r/tmp_{}.mp4 {} $e && mv build/r/tmp_{}.mp4 $o'
else L=$2
{ for f in $(ls build/p/0*.mp4 | sort); do i=$((10#$(basename $f .mp4))); [ $i -lt 960 ] && echo "file '$PWD/$f'"; done; for f in $(ls build/q/0*.mp4 | sort); do i=$((10#$(basename $f .mp4))); [ $i -lt 4032 ] && echo "file '$PWD/$f'"; done; for f in $(ls build/r/[01]*.mp4 | sort); do echo "file '$PWD/$f'"; done; } > build/list.txt || true
ffmpeg -v error -y -f concat -safe 0 -i build/list.txt -c:v libx264 -crf ${CRF:-21} -maxrate ${BR:-3400k} -bufsize 7000k -preset ${PRE:-fast} -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an build/film_tmp.mp4 && mv build/film_tmp.mp4 build/film_v.mp4
A=build/film_${L}_hum.wav; O=out/L1-film-${L^^}.mp4; G=$(ffmpeg -hide_banner -i $A -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;s=sys.stdin.read();d=json.loads(s[s.rindex('{'):s.rindex('}')+1]);print(round(-15.5-float(d['input_i']),2))")
ffmpeg -v error -y -i build/film_v.mp4 -i $A -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,aresample=192000,alimiter=limit=0.79:attack=4:release=60:level=0,aresample=48000" -c:a aac -b:a 192k -movflags +faststart $O; ffprobe -v error -show_entries format=duration,size -of compact $O; fi
