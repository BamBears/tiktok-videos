#!/usr/bin/env bash
# One-time setup for the stickman series in a fresh Linux sandbox (about 3-5 minutes).
# - Python libs (skia for drawing, kokoro-onnx for the narrator voice)
# - Kokoro-82M weights (Apache-2.0) re-assembled from npm shards (Hugging Face is not reachable here)
# - Engine files copied to /home/claude/ep (every episode imports stick.py from there)
# Run from anywhere:  bash <repo>/stickman_system/setup.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
pip install --break-system-packages -q skia-python onnxruntime kokoro-onnx soundfile scipy pillow numpy
mkdir -p /home/claude/ep /home/claude/tts /home/claude/dl
cp "$HERE"/stick.py "$HERE"/render.py "$HERE"/stills.py "$HERE"/tts.py "$HERE"/finish.sh /home/claude/ep/
if [ ! -s /home/claude/tts/kokoro-fp16.onnx ] || [ ! -s /home/claude/tts/voices-v1.0.bin ]; then
  cd /home/claude/dl
  get() { mkdir -p "$1"; curl -sSL -o "$1/pkg.tgz" "https://registry.npmjs.org/$2"; tar -xzf "$1/pkg.tgz" -C "$1" --no-same-owner; }
  get fp16 kokoro-fp16-shards/-/kokoro-fp16-shards-1.0.4.tgz
  get q8 kokoro-q8-shards/-/kokoro-q8-shards-1.0.0.tgz
  get voices @avoryn/voz-kokoro-p2/-/voz-kokoro-p2-1.0.0.tgz
  cat fp16/package/kokoro-fp16.part{0..9}.bin > /home/claude/tts/kokoro-fp16.onnx
  cat q8/package/kokoro-q8.part{0..5}.bin > /home/claude/tts/kokoro-q8.onnx
  cp voices/package/voices-v1.0.bin.part0 /home/claude/tts/voices-v1.0.bin
fi
fc-list | grep -qi "InterDisplay-Black" || echo "WARNING: Inter Display Black font missing (captions)"
fc-list | grep -qi "Anton" || echo "WARNING: Anton font missing (titles)"
python3 -c "import skia, kokoro_onnx; print('engine ok')"
echo "Setup done: engine in /home/claude/ep, voice in /home/claude/tts"
