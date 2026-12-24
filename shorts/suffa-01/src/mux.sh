#!/usr/bin/env bash
# usage: src/mux.sh voice.mp3   -> out/Suffa-01-KG.mp4 (no speed change, no music, no paid calls)
set -euo pipefail; cd "$(dirname "$0")/.."; V="$1"; M=out/Suffa-01-KG-draft-silent.mp4; T=54.625
BR=$(python3 -c "print(int((28_000_000*8/$T-192_000)/1000))"); BR=$(( BR>3800 ? 3800 : BR ))
AF="apad,atrim=0:$T,loudnorm=I=-15:TP=-1.5:LRA=11:linear=true,aresample=48000"
ffmpeg -v error -y -i "$M" -c:v libx264 -b:v ${BR}k -pass 1 -passlogfile build/p -preset slow -pix_fmt yuv420p -an -f null /dev/null
ffmpeg -v error -y -i "$M" -i "$V" -map 0:v -map 1:a -c:v libx264 -b:v ${BR}k -pass 2 -passlogfile build/p -preset slow -pix_fmt yuv420p -af "$AF" -c:a aac -b:a 192k -movflags +faststart out/Suffa-01-KG.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration:format=size -of compact out/Suffa-01-KG.mp4
