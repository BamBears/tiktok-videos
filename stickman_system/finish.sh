#!/usr/bin/env bash
# Join the rendered scenes, add the mix, and make a check sheet.
# Usage: bash /home/claude/ep/finish.sh /home/claude/ep5 sm05_topic.mp4
# Needs EPDIR/render/list.txt + seg_XX.mp4 (render.py) and EPDIR/mix.wav (audio_mix.py).
set -euo pipefail
EPDIR=$(realpath "$1"); NAME="$2"
cd "$EPDIR/render"
for f in $(sed -e "s/file '//" -e "s/'//" list.txt); do [ -f "$f" ] || { echo "MISSING $f - render it first"; exit 1; }; done
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy video_only.mp4
ffmpeg -v error -y -i video_only.mp4 -i ../mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart "$EPDIR/${NAME%.mp4}.part.mp4"
mv "$EPDIR/${NAME%.mp4}.part.mp4" "$EPDIR/$NAME"
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of compact "$EPDIR/$NAME"
# 12 evenly spaced frames -> check_sheet.png (look at it before publishing)
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$EPDIR/$NAME")
mkdir -p "$EPDIR/chk"; rm -f "$EPDIR"/chk/f_*.png
for i in $(seq 0 11); do
  T=$(python3 -c "print(round(($i + 0.5) * $D / 12, 2))")
  ffmpeg -v error -y -ss "$T" -i "$EPDIR/$NAME" -frames:v 1 -vf scale=270:480 "$EPDIR/chk/f_$(printf %02d $i).png"
done
python3 - "$EPDIR" <<'EOF'
import sys, glob
from PIL import Image
d = sys.argv[1]; fs = sorted(glob.glob(d + '/chk/f_*.png'))
sh = Image.new('RGB', (270 * 6, 480 * 2))
for i, f in enumerate(fs): sh.paste(Image.open(f), ((i % 6) * 270, (i // 6) * 480))
sh.save(d + '/check_sheet.png'); print('check sheet:', d + '/check_sheet.png')
EOF
