#!/usr/bin/env bash
# usage: GEN=dir film_build.sh LANG   chapters 1-3 as one film. Needs build/p/00000..00880.mp4 (chapter 1, ch1_build.sh) and build/film_LANG_*.wav
set -euo pipefail; cd "$(dirname "$0")/.."; L=$1; N=$(python3 -c "import sys;sys.path.insert(0,'src');from ch23_times import T;print(round(T*24))"); K=96; mkdir -p build/q out
if [ ! -f build/film_v.mp4 ]; then
seq 960 $K $((N-1)) | xargs -P "$(nproc)" -I{} bash -c 'o=build/q/$(printf %05d {}).mp4; [ -f $o ] && exit 0; e=$(({}+'$K')); [ $e -gt '$N' ] && e='$N'; OMP_NUM_THREADS=1 python3 src/ch23_render.py build/q/tmp_{}.mp4 {} $e && mv build/q/tmp_{}.mp4 $o'
{ for i in 00000 00080 00160 00240 00320 00400 00480 00560 00640 00720 00800 00880; do echo "file '$PWD/build/p/$i.mp4'"; done; for f in $(ls build/q/0*.mp4 | sort); do echo "file '$PWD/$f'"; done; } > build/list.txt
ffmpeg -v error -y -f concat -safe 0 -i build/list.txt -c:v libx264 -crf 20 -maxrate 4200k -bufsize 8400k -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an build/film_tmp.mp4 && mv build/film_tmp.mp4 build/film_v.mp4; fi
for v in hum nohum; do O=out/L1-ch1-3-${L^^}-$v.mp4
G=$(ffmpeg -hide_banner -i build/film_${L}_nohum.wav -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;s=sys.stdin.read();d=json.loads(s[s.rindex('{'):s.rindex('}')+1]);print(round(-15.5-float(d['input_i']),2))")
ffmpeg -v error -y -i build/film_v.mp4 -i build/film_${L}_$v.wav -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,aresample=192000,alimiter=limit=0.79:attack=4:release=60:level=0,aresample=48000" -c:a aac -b:a 192k -movflags +faststart $O; ffprobe -v error -show_entries format=duration,size -of compact $O; done
