"""Fit every line to its time slot: writes speeds.json (per-line speed) so nothing overlaps. Run after picking a new voice."""
import json, subprocess, soundfile as sf
M={'hook':1.02,'story':1.0,'excited':1.08,'deadpan':.93,'dramatic':.92,'soft':.95,'punchline':.97}
END=[2.75,6.95,9.95,12.05,14.25,17.2,19.0,22.1,24.65,28.25,31.15,32.75,35.5,37.85,40.1,42.1,45.35,48.4,50.5,54.45,58.3,62.3,65.05,67.65,69.5,72.5]
L=json.load(open('lines.json'))['lines']; sp=[M[l['mood']] for l in L]
for it in range(4):
    for l,s in zip(L,sp): l['speed']=round(s,3)
    json.dump({'lines':L},open('lines.json','w'),indent=1)
    subprocess.run(['python3','../../engine/tts_fable.py','lines.json','e05'],check=True,capture_output=True)
    bad=0
    for i,l in enumerate(L):
        d=sf.info(f'/home/claude/tts/e05_{i}.wav').duration; w=END[i]-l['t']-.05
        if d>w: sp[i]*=d/w*1.01; bad+=1
    print(it,'too long:',bad)
    if not bad: break
for i,l in enumerate(L):
    d=sf.info(f'/home/claude/tts/e05_{i}.wav').duration; print(i,l['t'],round(l['t']+d,2),'x%.2f'%(1.08*l['speed']),l['text'])
