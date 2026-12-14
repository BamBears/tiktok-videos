import json, os, sys, subprocess
sys.path.insert(0, '/home/claude/stories/kit'); sys.path.insert(0, '/home/claude/t04')
from sfx import *
import t04
from t04 import wt, SCENES, DUR
HERE = os.path.dirname(os.path.abspath(__file__))
SONG = '/home/claude/tiktok-videos/stickman_system/music/crucified_song.m4a'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SONG, '-ac', '1', '-ar', '48000', os.path.join(HERE, 'song48.wav')], check=True)
song, sr = sf.read(os.path.join(HERE, 'song48.wav')); assert sr == SR
OFF = 20.0
seg_ = song[int(OFF * SR):]
N = int(DUR * SR)
if len(seg_) < N:   # loop back to 0:20 with a 2 s crossfade
    xf = 2 * SR; out = seg_.copy()
    while len(out) < N + xf:
        out = np.concatenate([out[:-xf], out[-xf:] * np.linspace(1, 0, xf) + seg_[:xf] * np.linspace(0, 1, xf), seg_[xf:]])
    seg_ = out
song = seg_[:N]; song = song / np.max(np.abs(song))
song[:int(0.5 * SR)] *= np.linspace(0, 1, int(0.5 * SR))
b = Bus(DUR)
for s in SCENES[1:-1]:
    b.add(whoosh(0.4), s[0] - 0.2, 0.12)
b.add(boom(1.5), wt('three'), 0.4); b.add(sting(1.5), wt('xerxes') - 0.05, 0.3)
for i in range(8):
    b.add(thud(), wt('wave') + i * 0.22, 0.2, -0.3 + 0.08 * i)
b.add(boom(1.2), wt('days') + 0.2, 0.3); b.add(sting(1.5), wt('ephialtes'), 0.3); b.add(boom(1.5), wt('secret') + 0.1, 0.35)
b.add(sting(1.5), wt('elite'), 0.3); b.add(sting(1.5), wt('surrounded') - 0.2, 0.35)
b.add(boom(1.5), wt('stayed') - 0.1, 0.45); b.add(boom(1.2), wt('seven'), 0.3)
for i in range(8):
    b.add(thud(), wt('spears') + 0.4 + i * 0.3, 0.18, -0.3 + 0.07 * i)
b.add(sting(2.0), wt('fell'), 0.4); b.add(boom(2.0), wt('bought'), 0.45)
b.add(boom(1.0), wt('sea'), 0.3); b.add(boom(1.0), wt('land'), 0.3)
mix(HERE, b, song, DUR, music_gain=0.60, sfx_gain=0.55)
