#!/usr/bin/env bash
# usage: mux1.sh SHORT NAME   finished picture build/vSHORT.mp4 + build/mix_SHORT_NAME.wav -> out/Short-23.SHORT-NAME.mp4
set -euo pipefail; cd "$(dirname "$0")/.."; N=$1; L=$2; A=build/mix_${N}_$L.wav; O=out/Short-23.$N-$L.mp4; G=$(ffmpeg -hide_banner -i $A -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;s=sys.stdin.read();d=json.loads(s[s.rindex('{'):s.rindex('}')+1]);print(round(-15-float(d['input_i']),2))")
ffmpeg -v error -y -i build/v$N.mp4 -i $A -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,aresample=192000,alimiter=limit=0.74:attack=4:release=60:level=0,aresample=48000" -c:a aac -b:a 192k -movflags +faststart $O; ls -la $O
