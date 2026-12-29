#!/usr/bin/env bash
# usage: GEN=dir SND=dir ch1_build.sh LANG   (picture is drawn once; out/L1-ch1-LANG-hum.mp4 and -nohum.mp4; clean picture build/ch1_silent.mp4)
set -euo pipefail; cd "$(dirname "$0")/.."; L=$1; N=1046; S=80; mkdir -p build/p out
if [ ! -f build/ch1_silent.mp4 ]; then
seq 0 $S $((N-1)) | xargs -P "$(nproc)" -I{} bash -c 'o=build/p/$(printf %05d {}).mp4; [ -f $o ] && exit 0; e=$(({}+'$S')); [ $e -gt '$N' ] && e='$N'; OMP_NUM_THREADS=1 python3 src/ch1_render.py build/p/tmp_{}.mp4 {} $e && mv build/p/tmp_{}.mp4 $o'
for f in $(ls build/p/0*.mp4 | sort); do echo "file '$PWD/$f'"; done > build/p/list.txt; ffmpeg -v error -y -f concat -safe 0 -i build/p/list.txt -c copy build/ch1_silent.mp4; fi
for v in hum nohum; do A=build/ch1_${L}_$v.wav; O=out/L1-ch1-${L^^}-$v.mp4
G=$(ffmpeg -hide_banner -i build/ch1_${L}_nohum.wav -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;s=sys.stdin.read();d=json.loads(s[s.rindex('{'):s.rindex('}')+1]);print(round(-15.5-float(d['input_i']),2))")
[ $v = hum ] && ffmpeg -v error -y -i build/ch1_silent.mp4 -c:v libx264 -crf 19 -maxrate 5200k -bufsize 9000k -preset slow -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an build/ch1_v.mp4
ffmpeg -v error -y -i build/ch1_v.mp4 -i $A -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,aresample=192000,alimiter=limit=0.79:attack=4:release=60:level=0,aresample=48000" -c:a aac -b:a 192k -shortest -movflags +faststart $O; ffprobe -v error -show_entries format=duration,size -of compact $O; done
