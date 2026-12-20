import re
src=open('../e03_volcano/volcano.js').read().split('// ================= VOLCANO EPISODE =================')[0]
src=src.replace("'volcano.json'","'gravity.json'")
src=src.replace("// pond\n{","// pond\nconst PONDM = [];\n{",1)
src=src.replace("p.position.set(pondX, 0.06, pondZ); scene.add(p);","p.position.set(pondX, 0.06, pondZ); scene.add(p); PONDM.push(p);")
src=src.replace("p2.position.set(pondX + 1.5, 0.08, pondZ - 1); scene.add(p2);","p2.position.set(pondX + 1.5, 0.08, pondZ - 1); scene.add(p2); PONDM.push(p2);")
src=src.replace("0.12, pondZ + R(-pondRZ * 0.6, pondRZ * 0.6)); scene.add(l);","0.12, pondZ + R(-pondRZ * 0.6, pondRZ * 0.6)); scene.add(l); PONDM.push(l);")
src=src.replace("fireGroup.position.set(fireX, 0, fireZ); scene.add(fireGroup);","fireGroup.position.set(fireX, 0, fireZ);")
assert src.count('PONDM.push')==3
open('/home/claude/village/gravity.js','w').write(src+open('episode.js').read())
open('/home/claude/village/gravity.html','w').write(open('../e03_volcano/volcano.html').read().replace('volcano.js','gravity.js'))
