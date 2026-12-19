import sys
sys.argv=['x','none']
src=open('cap.py').read().split("    if mode == 'still'")[0].replace("'PAGE', 'index.html'","'PAGE','volcano.html'").replace("'PORT', '8765'","'PORT','8871'")
src+='''
    prev=None; ev={}
    for f in range(0,2646,3):
        if 109<=f<134: continue
        o=pg.evaluate(f'window.visSet({f})')
        if prev and prev['shot']==o['shot']:
            for k,v in o['v'].items():
                if k in prev['v'] and prev['v'][k]!=v: ev.setdefault(o['shot'],[]).append((round(f/30,1),k,v))
        prev=o
    for s,e in ev.items(): print(s,len(e),e[:14])
    b.close()
'''
exec(src)
