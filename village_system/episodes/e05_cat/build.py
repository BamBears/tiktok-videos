"""Glue: engine half of volcano.js + reusable blocks of e04's episode.js + this episode -> /home/claude/village/cat.js"""
eng = open('../e03_volcano/volcano.js').read().split('// ================= VOLCANO EPISODE =================')[0].replace("'volcano.json'", "'cat.json'")
eng = eng.replace("fireGroup.position.set(fireX, 0, fireZ); scene.add(fireGroup);", "fireGroup.position.set(fireX, 0, fireZ);")
g = open('../e04_gravity/episode.js').read()
cut = lambda a, b: g[g.index(a):g.index(b, g.index(a))]
looks = cut('V[BOBI].tunic0', '// ---------- props ----------').replace('V[SLEEP]', 'V[5]').replace('V[CHASE]', 'V[6]')
poses = cut('    switch (o.pose) {', '    const sock =').replace("      case 'flat'", "      case 'signup': aL.rotation.set(-2.2, 0, 0.35); aR.rotation.set(-2.2, 0, -0.35); break;\n      case 'rake': { const k = Math.sin(t * 15) * 0.2; aL.rotation.set(-2.0 + k, 0, 0.5); aR.rotation.set(-2.3 + k, 0, -0.4); break; }\n      case 'hammer': { const k = Math.abs(Math.sin(t * 9 + i)); aR.rotation.set(-0.6 - k * 2.0, 0, 0); aL.rotation.set(-0.9, 0, 0.3); break; }\n      case 'flat'")
P = {'LOOKS': looks, 'SHEEP': cut('// sheep', '// fish (nose'), 'HAND': cut('const hand = new THREE.Group()', 'const hookM'), 'CLOUDS': cut('// clouds', 'const cloudX'),
     'POOLS': cut('const CRN = 620', '// [t, [s,y,l]'), 'TEXT': cut('// ---------- text helpers', '// ---------- shots'), 'POSES': poses, 'TAIL': g[g.index('window.renderFrame ='):]}
s = open('episode.js').read()
for k, v in P.items(): assert s.count('//@@'+k) == 1, k; s = s.replace('//@@'+k, v)
# houses on the cat: [s, l, time, yaw, tilt]
s = s.replace('// ---------- THE CAT', "const CTH = [[0, -3, 58.75, 0.1, 0], [-15, -4, 59.25, 0.3, 0.1], [15, -4, 59.75, -0.2, -0.1], [27, -3, 60.3, -0.35, -0.22], [6, -13, 60.8, 0, 0], [-8, -13, 61.2, 0.15, 0]];\n// ---------- THE CAT", 1)
open('/home/claude/village/cat.js', 'w').write(eng + s)
open('/home/claude/village/cat.html', 'w').write(open('../e03_volcano/volcano.html').read().replace('volcano.js', 'cat.js'))
