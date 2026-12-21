"""Glue: engine half of volcano.js + reusable blocks of e04's episode.js + this episode -> /home/claude/village/chicken.js"""
eng = open('../e03_volcano/volcano.js').read().split('// ================= VOLCANO EPISODE =================')[0].replace("'volcano.json'", "'chicken.json'")
eng = eng.replace("fireGroup.position.set(fireX, 0, fireZ); scene.add(fireGroup);", "fireGroup.position.set(fireX, 0, fireZ);")
g = open('../e04_gravity/episode.js').read()
cut = lambda a, b: g[g.index(a):g.index(b, g.index(a))]
looks = cut('V[BOBI].tunic0', '// ---------- props ----------').replace('V[SLEEP]', 'V[5]').replace('V[CHASE]', 'V[6]')
poses = cut('    switch (o.pose) {', '    const sock =').replace("      case 'flat'", "      case 'signup': aL.rotation.set(-2.2, 0, 0.35); aR.rotation.set(-2.2, 0, -0.35); break;\n      case 'crack': { const k = Math.abs(Math.sin(t * 7)); aL.rotation.set(-1.3 - k * 0.5, 0, 0.35); aR.rotation.set(-1.3 - k * 0.5, 0, -0.35); break; }\n      case 'flat'")
P = {'LOOKS': looks, 'SHEEP': cut('// sheep', '// fish (nose'), 'HAND': cut('const hand = new THREE.Group()', 'const hookM'), 'CLOUDS': cut('// clouds', 'const cloudX'),
     'POOLS': cut('const CRN = 620', '// [t, [s,y,l]'), 'TEXT': cut('// ---------- text helpers', '// ---------- shots'), 'POSES': poses, 'TAIL': g[g.index('window.renderFrame ='):]}
s = open('episode.js').read()
for k, v in P.items(): assert s.count('//@@'+k) == 1, k; s = s.replace('//@@'+k, v)
open('/home/claude/village/chicken.js', 'w').write(eng + s)
open('/home/claude/village/chicken.html', 'w').write(open('../e03_volcano/volcano.html').read().replace('volcano.js', 'chicken.js'))
