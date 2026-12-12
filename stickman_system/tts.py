"""Series narrator. Usage:  python3 -I tts.py /home/claude/ep5

Reads <episode dir>/script.json:
  {"say": {"1919,": "nineteen nineteen,"},            # how a caption word is spoken (optional)
   "lines": [["Caption text of line one.", 0.35], ...]}  # (caption, gap after in seconds)
Writes <episode dir>/narration.wav (24 kHz) and <episode dir>/timings.json:
  {"duration": s, "lines": [{"text", "s", "e", "words": [{"w", "s", "e"}]}]}
Word times are spread over each line in proportion to phoneme length; they drive every sync point.
Aim for 63-75 s total (TikTok pays only for videos over 1 minute)."""
import json, os, re, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

TTS = '/home/claude/tts/'
VOICE = 'am_adam'         # series narrator (Sam picked voice #2, Dec 11 2026). Very expressive delivery: see EXPRESSIVE in STYLE.md.
SPEED = 1.22          # Sam (Dec 7): faster, more talking. A script can override with "speed".
LEAD_IN = 0.25            # silence before the first word
TAIL = 1.2                # silence after the last word


def trim(a, sr, thr=0.012, pad=0.03):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a
    s = max(0, idx[0] - int(pad * sr)); e = min(len(a), idx[-1] + int(pad * sr))
    return a[s:e]


def main(epdir):
    spec = json.load(open(os.path.join(epdir, 'script.json')))
    say = spec.get('say', {})
    speed = spec.get('speed', SPEED)
    k = Kokoro(TTS + 'kokoro-fp16.onnx', TTS + 'voices-v1.0.bin')
    k8 = None
    sr = 24000
    out = [np.zeros(int(LEAD_IN * sr), np.float32)]
    t = LEAD_IN
    lines = []
    for item in spec['lines']:
        caption, gap = item[0], item[1]
        lspeed = item[2] if len(item) > 2 else speed   # optional 3rd value: this line's own speed (slow = dramatic, fast = panic)
        cap_words = caption.split()
        sp_chunks = [say.get(w, w) for w in cap_words]
        spoken = ' '.join(sp_chunks)
        a, sr = k.create(spoken, voice=spec.get('voice', VOICE), speed=lspeed, lang='en-us')
        if len(a) < 0.3 * sr:  # rare fp16 glitch (empty audio): fall back to the int8 model
            k8 = k8 or Kokoro(TTS + 'kokoro-q8.onnx', TTS + 'voices-v1.0.bin')
            a, sr = k8.create(spoken, voice=spec.get('voice', VOICE), speed=lspeed, lang='en-us')
            print('  (fallback model for:', caption, ')')
        a = trim(a.astype(np.float32), sr)
        dur = len(a) / sr
        weights = []
        for chunk, cw in zip(sp_chunks, cap_words):
            ph = k.tokenizer.phonemize(re.sub(r"[^\w' -]", '', chunk), 'en-us')
            weights.append(max(1, len(ph)) + (3 if cw[-1] in ',.' else 0))
        tot = sum(weights); words = []; acc = t
        for cw, w in zip(cap_words, weights):
            d = dur * w / tot
            words.append({'w': cw, 's': round(acc, 3), 'e': round(acc + d, 3)})
            acc += d
        lines.append({'text': caption, 's': round(t, 3), 'e': round(t + dur, 3), 'words': words})
        out.append(a); t += dur
        out.append(np.zeros(int(gap * sr), np.float32)); t += gap
    out.append(np.zeros(int(TAIL * sr), np.float32)); t += TAIL
    audio = np.concatenate(out)
    audio = audio / np.abs(audio).max() * 0.89
    sf.write(os.path.join(epdir, 'narration.wav'), audio, sr)
    json.dump({'duration': round(len(audio) / sr, 3), 'lines': lines},
              open(os.path.join(epdir, 'timings.json'), 'w'), indent=1)
    for l in lines:
        print(f"{l['s']:6.2f}-{l['e']:6.2f}  " + ' '.join(f"{w['w']}@{w['s']:.2f}" for w in l['words']))
    print('TOTAL', round(len(audio) / sr, 2), 's')


if __name__ == '__main__':
    main(os.path.abspath(sys.argv[1]))
