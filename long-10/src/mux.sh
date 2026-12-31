#!/usr/bin/env bash
# usage: mux.sh NAME   build/film_v.mp4 (finished picture, not encoded again) + build/mix_NAME.wav -> out/L10-film-NAME.mp4
set -euo pipefail; cd "$(dirname "$0")/.."; L=$1; A=build/mix_$L.wav; V=build/film_v.mp4; O=out/L10-film-${L^^}.mp4; mkdir -p out; G=$(ffmpeg -hide_banner -i $A -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;s=sys.stdin.read();d=json.loads(s[s.rindex('{'):s.rindex('}')+1]);print(round(-15.5-float(d['input_i']),2))")
ffmpeg -v error -y -i $V -i $A -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,aresample=192000,alimiter=limit=0.79:attack=4:release=60:level=0,aresample=48000" -c:a aac -b:a 192k -movflags +faststart $O; ffprobe -v error -show_entries format=duration,size -of compact $O
