"""Narrator "Marcus" (Sam picked this voice): Kokoro am_michael*0.6 + am_fenrir*0.4, speed 1.0, plus warm EQ chain.
Usage: python3 tts_marcus.py <lines.json> <prefix>
lines.json = {"lines": [{"t": 0.3, "text": "..."}, ...]}  -> writes /home/claude/tts/<prefix>_<i>.wav and prints durations."""
import sys, json, os, subprocess, soundfile as sf
from kokoro_onnx import Kokoro
T = '/home/claude/tts'
model = next(p for p in [f'{T}/kokoro-v1.0.onnx', f'{T}/kokoro-fp16.onnx'] if os.path.exists(p))
k = Kokoro(model, f'{T}/voices-v1.0.bin')
v = k.get_voice_style('am_michael') * 0.6 + k.get_voice_style('am_fenrir') * 0.4
chain = ("highpass=f=70,equalizer=f=160:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=2,"
         "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aecho=0.8:0.5:22:0.12")
lines = json.load(open(sys.argv[1]))['lines']
for i, L in enumerate(lines):
    s, sr = k.create(L['text'], voice=v, speed=1.0, lang='en-us')
    sf.write('/tmp/_tts.wav', s, sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/_tts.wav', '-af', chain, '-ar', '44100', f'{T}/{sys.argv[2]}_{i}.wav'], check=True)
    print(i, round(L['t'], 2), '->', round(L['t'] + len(s) / sr, 2), L['text'])
