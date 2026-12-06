"""Narration for the WWII test episode (Stalingrad).
Synthesizes each line with the series narrator voice, trims silence, adds gaps,
and writes narration.wav plus timings.json (per line and per word)."""
import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

TTS = '/home/claude/tts/'
VOICE = 'am_michael'      # series narrator: young male, warm, American
SPEED = 1.12

# How a caption word is spoken (numbers, foreign words)
SAY = {
    '1942.': 'nineteen forty-two.',
    '91,000': 'ninety-one thousand',
    '5,000': 'five thousand',
    'Rattenkrieg.': 'Ratten-kreeg.',
}

# (caption text, gap after in seconds)
LINES = [
    ("The bloodiest battle in human history was fought over a single city.", 0.30),
    ("Stalingrad, 1942.", 0.18),
    ("Hitler's army smashed into the city, and the fighting went street by street, room by room.", 0.25),
    ("The Germans called it Rattenkrieg. Rat war.", 0.30),
    ("Then winter hit. Minus thirty degrees.", 0.22),
    ("The Soviets surrounded nearly a quarter million Germans.", 0.22),
    ("Starving and frostbitten, they ate their horses, their dogs, even rats.", 0.35),
    ("In the end, 91,000 surrendered.", 0.25),
    ("Only about 5,000 ever made it home.", 0.0),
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
    sf.write('/home/claude/ep/narration.wav', audio, sr)
    json.dump({'duration': round(len(audio) / sr, 3), 'lines': lines}, open('/home/claude/ep/timings.json', 'w'), indent=1)
    for l in lines:
        print(f"{l['s']:6.2f}-{l['e']:6.2f}  {l['text']}")
    print('TOTAL', round(len(audio) / sr, 2), 's')


if __name__ == '__main__':
    main()
