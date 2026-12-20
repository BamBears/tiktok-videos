"""Narrator "Fable" (Sam picked this voice on Dec 20 2026, option 8 of 12; replaces Marcus): Kokoro bm_fable, British storyteller, x1.08.
Sam (Dec 19): "make the talking more natural". So this script:
  - cleans text for natural prosody (no "..." stalls, no ALL-CAPS spelling, always ends with punctuation),
  - sets the speed per line from a "mood" (or an explicit "speed"),
  - trims Kokoro's dead air, evens out loudness, and uses a light, dry mic chain (no echo).
Usage: python3 tts_fable.py <lines.json> <prefix>
lines.json = {"lines": [{"t": 0.3, "text": "...", "mood": "hook"}, ...]}
moods: hook 1.02, story 1.0 (default), excited 1.08, deadpan 0.93, dramatic 0.92, soft 0.95, punchline 0.97
Writes /home/claude/tts/<prefix>_<i>.wav and prints start -> end for every line (check for overlaps)."""
import sys, json, os, re, subprocess
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

T = '/home/claude/tts'
MOOD = {'hook': 1.02, 'story': 1.0, 'excited': 1.08, 'deadpan': 0.93, 'dramatic': 0.92, 'soft': 0.95, 'punchline': 0.97}
model = next(p for p in [f'{T}/kokoro-v1.0.onnx', f'{T}/kokoro-fp16.onnx'] if os.path.exists(p))
k = Kokoro(model, f'{T}/voices-v1.0.bin')
voice = k.get_voice_style('bm_fable')
CHAIN = ("highpass=f=75,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1.4:g=1.5,"
         "equalizer=f=7500:t=q:w=2:g=-2,acompressor=threshold=-22dB:ratio=2:attack=8:release=120")


def clean(s):
    s = s.strip()
    s = re.sub(r'\s*\.\.\.+\s*(?=\S)', ', ', s)          # "Then... it came" -> "Then, it came"
    s = re.sub(r'\.\.\.+$', '.', s)
    s = re.sub(r'\b([A-Z]{2,})\b', lambda m: m.group(1) if m.group(1) in ('OK', 'UFO', 'TV') else m.group(1).lower(), s)
    s = s.replace(' - ', ', ')
    if s and s[-1] not in '.!?': s += '.'
    return s


def trim(x, sr, thr=0.012, pad=0.04):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0: return x
    a = max(0, idx[0] - int(pad * sr)); b = min(len(x), idx[-1] + int(pad * 2 * sr))
    return x[a:b]


lines = json.load(open(sys.argv[1]))['lines']
prev_end = -1
for i, L in enumerate(lines):
    spd = 1.08 * L.get('speed', MOOD.get(L.get('mood', 'story'), 1.0))
    s, sr = k.create(clean(L['text']), voice=voice, speed=spd, lang='en-gb')
    s = trim(np.asarray(s, dtype=np.float32), sr)
    s = s / (np.sqrt(np.mean(s ** 2)) + 1e-9) * 0.08          # same loudness every line
    sf.write('/tmp/_tts.wav', np.clip(s, -1, 1), sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/_tts.wav', '-af', CHAIN, '-ar', '44100',
                    f'{T}/{sys.argv[2]}_{i}.wav'], check=True)
    end = L['t'] + len(s) / sr
    flag = '  <-- OVERLAPS previous line' if L['t'] < prev_end + 0.15 else ''
    print(f"{i:2d} {L['t']:6.2f} -> {end:6.2f}  x{spd:.2f}  {clean(L['text'])}{flag}")
    prev_end = end
