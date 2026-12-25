#!/usr/bin/env bash
# usage: src/mux.sh voice.mp3   -> out/Suffa-02-KG-story.mp4 (no speed change, no music, no paid calls)
set -euo pipefail; cd "$(dirname "$0")/.."; V="$1"; M=out/Suffa-02-KG-story-silent.mp4; T=60.5
BR=$(python3 -c "print(int((28_000_000*8/$T-192_000)/1000))"); BR=$(( BR>3800 ? 3800 : BR ))
# one constant gain (natural dynamics kept): target -15 LUFS, true peak never above -1.5 dBTP
G=$(ffmpeg -hide_banner -i "$V" -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;s=sys.stdin.read();d=json.loads(s[s.rindex('{'):s.rindex('}')+1]);print(round(min(-15-float(d['input_i']),-1.5-float(d['input_tp'])),2))")
AF="volume=${G}dB,aresample=48000,apad,atrim=0:$T"
ffmpeg -v error -y -i "$M" -c:v libx264 -b:v ${BR}k -pass 1 -passlogfile build/q -preset slow -pix_fmt yuv420p -an -f null /dev/null
ffmpeg -v error -y -i "$M" -i "$V" -map 0:v -map 1:a -c:v libx264 -b:v ${BR}k -pass 2 -passlogfile build/q -preset slow -pix_fmt yuv420p -af "$AF" -c:a aac -b:a 192k -movflags +faststart out/Suffa-02-KG-story.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration:format=size -of compact out/Suffa-02-KG-story.mp4
