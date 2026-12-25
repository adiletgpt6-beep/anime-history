#!/usr/bin/env bash
# src/build.sh [voice.mp3]  — renders only missing parts; delete build/part_*.mp4 to redraw. No paid calls.
set -euo pipefail; cd "$(dirname "$0")/.."; mkdir -p build out
S="A:0:731 B:731:798 C:798:1212"
[ gen/trail.mp4 -nt build/part_B.mp4 ] && rm -f build/part_B.mp4 || true
for p in $S; do IFS=: read n a b <<<"$p"; [ -f build/part_$n.mp4 ] || (python3 src/render.py build/$n.tmp.mp4 $a $b && mv build/$n.tmp.mp4 build/part_$n.mp4) & done; wait
printf "file 'part_%s.mp4'\n" A B C > build/l.txt
ffmpeg -v error -y -f concat -safe 0 -i build/l.txt -c copy -movflags +faststart out/Suffa-01-KG-draft-silent.mp4
python3 src/make_srt.py > /dev/null
if [ $# -gt 0 ]; then src/mux.sh "$1"; fi
