#!/usr/bin/env bash
# Setup for the tiny-village 3D series (crazystorysfun3). ~3-6 min in a fresh sandbox.
# Work dir: /home/claude/village (engine + three.js + current episode files). Voice: /home/claude/tts.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
pip install --break-system-packages -q kokoro-onnx soundfile playwright opencv-python-headless numpy 2>&1 | grep -v -i warn || true
mkdir -p /home/claude/village /home/claude/tts
cp "$HERE"/engine/* /home/claude/village/
cd /home/claude/village && npm install --silent >/dev/null 2>&1 && ls node_modules/three/build/three.module.js
cd /home/claude/tts
if [ ! -s voices-v1.0.bin ]; then curl -sSL -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin; fi
if [ ! -s kokoro-v1.0.onnx ] && [ ! -s kokoro-fp16.onnx ]; then curl -sSL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx; fi
ls -la /home/claude/tts | head
test -x /usr/bin/google-chrome && echo "chrome ok" || echo "WARNING: /usr/bin/google-chrome missing (cap.py needs a Chrome/Chromium with SwiftShader WebGL)"
