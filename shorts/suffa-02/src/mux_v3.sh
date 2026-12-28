#!/usr/bin/env bash
# usage: mux_v3.sh silent.mp4 voice.wav|none out.mp4   (constant gain to -16 LUFS + peak limiter, no speed change, no music)
set -euo pipefail; cd "$(dirname "$0")/.."; M="$1"; V="$2"; O="$3"; T=${T:-57.25}; BR=${BR:-3750}; P=build/p_$(basename "$O" .mp4)
ffmpeg -v error -y -i "$M" -c:v libx264 -b:v ${BR}k -pass 1 -passlogfile $P -preset slow -pix_fmt yuv420p -an -f null /dev/null
X="-c:v libx264 -b:v ${BR}k -pass 2 -passlogfile $P -preset slow -pix_fmt yuv420p -movflags +faststart"
if [ "$V" = none ]; then ffmpeg -v error -y -i "$M" $X -an "$O"; else
G=$(ffmpeg -hide_banner -i "$V" -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;s=sys.stdin.read();d=json.loads(s[s.rindex('{'):s.rindex('}')+1]);print(round(-16-float(d['input_i']),2))")
ffmpeg -v error -y -i "$M" -i "$V" -map 0:v -map 1:a $X -af "volume=${G}dB,aresample=192000,alimiter=limit=0.79:attack=4:release=60:level=0,aresample=48000,apad,atrim=0:$T" -c:a aac -b:a 192k "$O"; fi
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,nb_read_frames,duration:format=size -of compact "$O"
