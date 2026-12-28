#!/usr/bin/env bash
# usage: [R=render_v7] render_v6_parts.sh out.mp4   (renders in parts on all cores, safe to run again after a stop)
set -euo pipefail; cd "$(dirname "$0")/.."; N=$(python3 -c "import json;print(round(json.load(open('config/cues_v6.json'))['end']*24))"); S=96; R=${R:-render_v6}; P=build/p_$R; mkdir -p $P
seq 0 $S $((N-1)) | xargs -P "$(nproc)" -I{} bash -c 'o='$P'/$(printf %05d {}).mp4; [ -f $o ] && exit 0; e=$(( {}+'$S' )); [ $e -gt '$N' ] && e='$N'; OMP_NUM_THREADS=1 python3 src/'$R'.py '$P'/tmp_{}.mp4 {} $e && mv '$P'/tmp_{}.mp4 $o'
for f in $(ls $P/0*.mp4 | sort); do echo "file '$PWD/$f'"; done > $P/list.txt; ffmpeg -v error -y -f concat -safe 0 -i $P/list.txt -c copy "$1"; ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv "$1"
