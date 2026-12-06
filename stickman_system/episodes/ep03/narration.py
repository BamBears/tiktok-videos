"""Narration for the WWII test episode (Stalingrad).
Synthesizes each line with the series narrator voice, trims silence, adds gaps,
and writes narration.wav plus timings.json (per line and per word)."""
import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

TTS = '/home/claude/tts/'
VOICE = 'am_michael'      # series narrator: young male, warm, American
SPEED = 1.12

# How a caption word is spoken (numbers, foreign words)
SAY = {}

# (caption text, gap after in seconds)
LINES = [
    ("If you fell into a black hole, you wouldn't be crushed. You'd be stretched into spaghetti.", 0.35),
    ("A black hole's gravity is so strong that past one invisible line, the event horizon, not even light can escape.", 0.3),
    ("Fall in feet first, and gravity pulls on your feet much harder than on your head.", 0.25),
    ("So your body stretches. Longer, and longer. Thinner, and thinner. Scientists really call this spaghettification.", 0.35),
    ("With a small black hole, it happens before you even reach the edge. You'd be torn apart.", 0.3),
    ("Black holes do this to entire stars, ripping them into long, glowing streams of gas.", 0.35),
    ("But here's the twist. The bigger the black hole, the gentler the stretch.", 0.25),
    ("The one at the center of our galaxy weighs about four million suns.", 0.3),
    ("At a giant one, you could cross the point of no return and feel nothing at all. At first.", 0.35),
    ("And to anyone watching from far away, it gets even stranger. Your clock seems to slow down. You fade to red, and freeze at the edge.", 0.3),
    ("What happens after that? No one knows. Nothing has ever come back to tell us.", 0.3),
    ("Whatever falls in, stays in. Forever.", 0.0),
]
LEAD_IN = 0.25   # silence before the first word
TAIL = 1.2       # silence after the last word


def trim(a, sr, thr=0.012, pad=0.03):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a
    s = max(0, idx[0] - int(pad * sr)); e = min(len(a), idx[-1] + int(pad * sr))
    return a[s:e]


def main():
    k = Kokoro(TTS + 'kokoro-fp16.onnx', TTS + 'voices-v1.0.bin')
    k8 = None
    sr = 24000
    out = [np.zeros(int(LEAD_IN * sr), np.float32)]
    t = LEAD_IN
    lines = []
    for caption, gap in LINES:
        cap_words = caption.split()
        sp_chunks = [SAY.get(w, w) for w in cap_words]
        spoken = ' '.join(sp_chunks)
        a, sr = k.create(spoken, voice=VOICE, speed=SPEED, lang='en-us')
        if len(a) < 0.3 * sr:  # rare fp16 glitch: fall back to the int8 model
            k8 = k8 or Kokoro(TTS + 'kokoro-q8.onnx', TTS + 'voices-v1.0.bin')
            a, sr = k8.create(spoken, voice=VOICE, speed=SPEED, lang='en-us')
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
    sf.write('/home/claude/ep3/narration.wav', audio, sr)
    json.dump({'duration': round(len(audio) / sr, 3), 'lines': lines}, open('/home/claude/ep3/timings.json', 'w'), indent=1)
    for l in lines:
        print(f"{l['s']:6.2f}-{l['e']:6.2f}  {l['text']}")
    print('TOTAL', round(len(audio) / sr, 2), 's')


if __name__ == '__main__':
    main()
