// ================= GRAVITY EPISODE =================
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const C = h => new THREE.Color(h);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const U = V3(D.U[0], 0, D.U[1]), A = V3(D.A[0], 0, D.A[1]);   // U = screen right (s), A = camera side (l)
const SL = (s, l, h = 0) => V3(U.x * s + A.x * l, h, U.z * s + A.z * l);
const YAW = Math.atan2(A.x, A.z);
const FW = h => { const c = Math.cos(h), s = Math.sin(h); return Math.atan2(U.z * c + A.z * s, U.x * c + A.x * s); }; // heading in (s,l) space -> world (0 = screen right, PI/2 = camera)
const TOTAL = 99.2, NF = Math.round(TOTAL * FPS);
const COLD = 3.5, CARD = 4.3;
const T_OFF = 19.75, T_LIFT = 22.7, T_MH = 27.6, T_POND = 29.9, T_ACHOO = 40.3, T_SPLAT = 41.8, T_CAST = 60.95, T_TOSS = 65.45, T_HOLD = 68.6, T_POP = 74.9, T_ON = 80.45, T_FALL = 82.95, T_PLAND = 84.75, T_HLAND = 87.1, T_FISH = 91.6, T_BONK = 96.5;
const simTime = t => t < 1.9 ? 70.6 + t * 0.6 : t < COLD ? 23.5 + (t - 1.9) * 0.9 : t < CARD ? 0 : t;
const BOBI = 0, TIMI = 1, MIKEI = 3, STEVEI = 4, SLEEP = 5, CHASE = 6;
const SPECIAL = [BOBI, TIMI, MIKEI, STEVEI, SLEEP, CHASE];
const HSL = houses.map(h => [h.base.x * U.x + h.base.z * U.z, h.base.x * A.x + h.base.z * A.z]);
const MH = D.mikeH, HL = houses[MH], INNER = D.inner, BS = -8, DY = 1.5;
const G = new THREE.Group(); G.rotation.y = YAW; scene.add(G);   // everything in G uses (s, y, l)
const hrg = mulberry(5); const HR = Array.from({ length: 4001 }, () => hrg());
const mesh = (geo, mat, p, par = G, sh = true) => { const m = new THREE.Mesh(geo, mat); if (p) m.position.set(...p); m.castShadow = sh; par.add(m); return m; };
const arc = (a, b, T, g, x) => { const k = clamp(x, 0, T); const vy = (b[1] - a[1] + 0.5 * g * T * T) / T; return [lerp(a[0], b[0], k / T), a[1] + vy * k - 0.5 * g * k * k, lerp(a[2], b[2], k / T)]; };
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

// ---------- looks ----------
V[BOBI].tunic0 = C('#ffcc1a'); V[TIMI].tunic0 = C('#3a8dde'); V[MIKEI].tunic0 = C('#ff6fa0'); V[STEVEI].tunic0 = C('#39b56a'); V[SLEEP].tunic0 = C('#9b59b6'); V[CHASE].tunic0 = C('#d8342c');
const beard = new THREE.Group(); V[BOBI].head.add(beard);
{ const m = toon('#7a4a22'); for (const [x, y, z, s] of [[0, -1.15, 0.95, 0.62], [-0.55, -0.95, 0.9, 0.5], [0.55, -0.95, 0.9, 0.5], [-0.95, -0.55, 0.7, 0.4], [0.95, -0.55, 0.7, 0.4], [0, -1.75, 0.95, 0.5], [0, -2.2, 1.0, 0.33]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(s, 12, 9), m); b.position.set(x, y, z); beard.add(b); } }
function face2(draw) { const c = document.createElement('canvas'); c.width = 256; c.height = 160; const x = c.getContext('2d'); x.lineCap = x.lineJoin = 'round'; x.strokeStyle = x.fillStyle = '#2a1a22'; draw(x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const blushF = (x, r = 14) => { x.fillStyle = 'rgba(255,110,130,0.6)'; for (const e of [60, 196]) { x.beginPath(); x.ellipse(e, 104, r, r * 0.65, 0, 0, 7); x.fill(); } x.fillStyle = '#2a1a22'; };
FACES.sad = face2(x => { x.lineWidth = 6; for (const e of [92, 164]) { x.beginPath(); x.ellipse(e, 76, 11, 13, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(e + 3, 71, 4, 0, 7); x.fill(); x.fillStyle = '#2a1a22'; } x.beginPath(); x.moveTo(70, 50); x.lineTo(104, 40); x.stroke(); x.beginPath(); x.moveTo(186, 50); x.lineTo(152, 40); x.stroke(); x.beginPath(); x.arc(128, 128, 16, 1.15 * Math.PI, 1.85 * Math.PI); x.stroke(); });
FACES.star = face2(x => { for (const e of [88, 168]) { x.fillStyle = '#ffd21a'; x.lineWidth = 4; x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 11 : 27; x.lineTo(e + Math.cos(a) * r, 70 + Math.sin(a) * r); } x.closePath(); x.fill(); x.stroke(); } x.fillStyle = '#7a2030'; x.lineWidth = 5; x.beginPath(); x.arc(128, 104, 24, 0, Math.PI); x.closePath(); x.fill(); x.stroke(); x.fillStyle = '#ff8a9a'; x.beginPath(); x.ellipse(128, 121, 12, 7, 0, 0, 7); x.fill(); });
FACES.scared = face2(x => { for (const e of [90, 166]) { x.fillStyle = '#fff'; x.lineWidth = 5; x.beginPath(); x.arc(e, 74, 20, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#2a1a22'; x.beginPath(); x.arc(e, 76, 6.5, 0, 7); x.fill(); } x.lineWidth = 6; x.beginPath(); x.moveTo(64, 46); x.lineTo(100, 32); x.stroke(); x.beginPath(); x.moveTo(192, 46); x.lineTo(156, 32); x.stroke(); x.fillStyle = '#5a1e28'; x.beginPath(); x.ellipse(128, 122, 15, 18, 0, 0, 7); x.fill(); x.stroke(); });
FACES.blank = face2(x => { for (const e of [92, 164]) { x.fillStyle = '#fff'; x.lineWidth = 5; x.beginPath(); x.arc(e, 74, 17, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#2a1a22'; x.beginPath(); x.arc(e, 74, 6, 0, 7); x.fill(); } x.lineWidth = 6; x.beginPath(); x.moveTo(114, 114); x.lineTo(142, 114); x.stroke(); });
FACES.angry = face2(x => { x.lineWidth = 8; for (const e of [92, 164]) { x.beginPath(); x.ellipse(e, 78, 11, 13, 0, 0, 7); x.fill(); } x.beginPath(); x.moveTo(70, 46); x.lineTo(108, 62); x.stroke(); x.beginPath(); x.moveTo(186, 46); x.lineTo(148, 62); x.stroke(); x.lineWidth = 7; x.beginPath(); x.moveTo(110, 114); x.lineTo(146, 114); x.stroke(); });
FACES.strain = face2(x => { x.lineWidth = 8; for (const s of [-1, 1]) { const c = 128 + s * 38; x.beginPath(); x.moveTo(c + s * 16, 58); x.lineTo(c - s * 12, 74); x.lineTo(c + s * 16, 88); x.stroke(); } x.fillStyle = '#fff'; x.lineWidth = 5; x.beginPath(); x.roundRect(102, 102, 52, 24, 6); x.fill(); x.stroke(); for (let i = 1; i < 4; i++) { x.beginPath(); x.moveTo(102 + i * 13, 102); x.lineTo(102 + i * 13, 126); x.stroke(); } blushF(x, 17); });
FACES.laugh = face2(x => { x.lineWidth = 8; for (const s of [-1, 1]) { const c = 128 + s * 40; x.beginPath(); x.moveTo(c + s * 16, 60); x.lineTo(c - s * 12, 74); x.lineTo(c + s * 16, 86); x.stroke(); } blushF(x, 16); x.fillStyle = '#7a2030'; x.lineWidth = 5; x.beginPath(); x.arc(128, 98, 32, 0, Math.PI); x.closePath(); x.fill(); x.stroke(); x.fillStyle = '#ff8a9a'; x.beginPath(); x.ellipse(128, 121, 16, 8, 0, 0, 7); x.fill(); x.fillStyle = '#8fd0ff'; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(128 + s * 84, 72, 9, 14, s * 0.5, 0, 7); x.fill(); } });
FACES.pre = face2(x => { x.lineWidth = 8; for (const s of [-1, 1]) { const c = 128 + s * 38; x.beginPath(); x.arc(c, 80, 14, Math.PI * 1.1, Math.PI * 1.9); x.stroke(); x.beginPath(); x.moveTo(c - 16, 44 + (s > 0 ? -6 : 6)); x.lineTo(c + 16, 44 + (s > 0 ? 6 : -6)); x.stroke(); } x.fillStyle = '#ff7a6a'; x.beginPath(); x.ellipse(128, 92, 15, 11, 0, 0, 7); x.fill(); x.fillStyle = '#5a1e28'; x.lineWidth = 5; x.beginPath(); x.ellipse(128, 126, 12, 14, 0, 0, 7); x.fill(); x.stroke(); });
FACES.achoo = face2(x => { x.lineWidth = 9; for (const s of [-1, 1]) { const c = 128 + s * 42; x.beginPath(); x.moveTo(c + s * 16, 56); x.lineTo(c - s * 14, 72); x.lineTo(c + s * 16, 88); x.stroke(); } x.fillStyle = '#5a1e28'; x.lineWidth = 6; x.beginPath(); x.ellipse(128, 114, 32, 28, 0, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#ff8a9a'; x.beginPath(); x.ellipse(128, 128, 18, 9, 0, 0, 7); x.fill(); });
FACES.breath = face2(x => { for (const e of [92, 164]) { x.fillStyle = '#fff'; x.lineWidth = 5; x.beginPath(); x.arc(e, 70, 20, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#2a1a22'; x.beginPath(); x.arc(e, 70, 6, 0, 7); x.fill(); } x.fillStyle = 'rgba(90,150,255,0.65)'; for (const e of [74, 182]) { x.beginPath(); x.arc(e, 112, 24, 0, 7); x.fill(); } x.lineWidth = 7; x.beginPath(); x.moveTo(112, 118); x.quadraticCurveTo(120, 110, 128, 118); x.quadraticCurveTo(136, 126, 144, 118); x.stroke(); });
FACES.sleep = face2(x => { x.lineWidth = 7; for (const e of [92, 164]) { x.beginPath(); x.arc(e, 68, 14, Math.PI * 0.12, Math.PI * 0.88); x.stroke(); } blushF(x, 15); x.fillStyle = '#5a1e28'; x.beginPath(); x.ellipse(128, 112, 10, 9, 0, 0, 7); x.fill(); });

// ---------- textures ----------
const starTex = spriteTex((x) => { x.fillStyle = '#ffe14a'; x.strokeStyle = '#2a1a22'; x.lineWidth = 7; x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 22 : 52; x.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); } x.closePath(); x.fill(); x.stroke(); });
const glyph = (s, col) => spriteTex(x => { x.font = '96px Lilita, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; x.strokeStyle = '#2a1a22'; x.lineWidth = 14; x.strokeText(s, 64, 68); x.fillStyle = col; x.fillText(s, 64, 68); });
const zTex = glyph('Z', '#bfe0ff');
const noteTex = spriteTex(x => { x.strokeStyle = x.fillStyle = '#2a1a22'; for (const [w, c] of [[22, '#2a1a22'], [9, '#fff']]) { x.strokeStyle = x.fillStyle = c; x.lineWidth = w; x.lineJoin = x.lineCap = 'round'; x.beginPath(); x.moveTo(52, 92); x.lineTo(52, 30); x.lineTo(94, 22); x.lineTo(94, 82); x.stroke(); for (const p of [[42, 94], [84, 84]]) { x.beginPath(); x.ellipse(p[0], p[1], 10 + w / 2.2, 7 + w / 2.2, -0.3, 0, 7); x.fill(); } } });

// ---------- props ----------
const wood = toon('#a8703c'), woodD = toon('#7a4b2a');
// dock
const dock = new THREE.Group(); G.add(dock);
{ for (let i = 0; i < 10; i++) { const p = mesh(new THREE.BoxGeometry(1.45, 0.4, 5.4), i % 2 ? wood : toon('#b98048'), [-20.2 + i * 1.55, DY - 0.2, 0], dock); p.receiveShadow = true; p.rotation.y = (HR[i] - 0.5) * 0.04; } for (const s of [-19, -13, -7.2]) for (const z of [-2.4, 2.4]) { mesh(new THREE.CylinderGeometry(0.38, 0.42, 1.5, 9), woodD, [s, 0.55, z], dock); } }
// empty pond: muddy bowl with a bath plug
const mud = new THREE.Group(); G.add(mud);
{ const cols = ['#7a5230', '#6b4527', '#5c3a20', '#4d2f19', '#40260f']; cols.forEach((c, i) => { const m = new THREE.Mesh(new THREE.CircleGeometry(16.9 - i * 2.9, 44), toon(c, { polygonOffset: true, polygonOffsetFactor: -3 - i, polygonOffsetUnits: -3 - i })); m.rotation.x = -Math.PI / 2; m.position.set(i * 0.15, 0.06 + i * 0.012, 0); m.receiveShadow = true; mud.add(m); });
  for (const [s, l, r] of [[6, 6, 1.6], [-3, 9, 1.1], [9, -6, 1.3], [1, -9, 1.0]]) { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 20), toon('#56b6ff', { polygonOffset: true, polygonOffsetFactor: -9, polygonOffsetUnits: -9 })); m.rotation.x = -Math.PI / 2; m.scale.x = 1.5; m.position.set(s, 0.13, l); mud.add(m); }
  mesh(new THREE.CylinderGeometry(1.5, 1.2, 0.8, 20), toon('#3a3a44'), [4.5, 0.4, 0.5], mud); mesh(new THREE.TorusGeometry(0.6, 0.14, 8, 20), toon('#d5dae4'), [4.5, 1.3, 0.5], mud); for (let i = 0; i < 9; i++) { const q = mesh(new THREE.TorusGeometry(0.32, 0.1, 6, 12), toon('#d5dae4'), [5.2 + i * 0.5, 0.35, 0.6 + Math.sin(i * 0.9) * 0.8], mud); q.rotation.set(i % 2 ? 1.2 : 0, i * 0.4, 0); } }
// bare earth under every house
const patchG = new THREE.Group(); G.add(patchG); const patch = []; HSL.forEach(([s, l], k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(11.6, 9.6), toon('#8a5a36', { polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); m.rotation.order = 'YXZ'; m.rotation.set(-Math.PI / 2, houses[k].outer.rotation.y - YAW, 0); if (k === MH) m.rotation.y = 0; m.position.set(s, 0.04, l); m.receiveShadow = true; patchG.add(m); patch.push(m); });
// boots
const mkBoot = () => { const g = new THREE.Group(); G.add(g); const m = toon('#6b4128'), iron = toon('#8d93a3'), dk = toon('#3a3e4a'); mesh(new THREE.CylinderGeometry(0.82, 0.74, 1.9, 14), m, [0, 1.5, 0], g); const f = mesh(new THREE.SphereGeometry(0.86, 16, 12), m, [0, 0.75, 0.6], g); f.scale.set(0.98, 0.8, 1.45); const c = mesh(new THREE.SphereGeometry(0.88, 16, 12), iron, [0, 0.68, 1.15], g); c.scale.set(1.02, 0.78, 1.02); mesh(new THREE.BoxGeometry(1.75, 0.42, 2.9), dk, [0, 0.21, 0.62], g); mesh(new THREE.TorusGeometry(0.84, 0.18, 8, 20), toon('#e8c48a'), [0, 2.42, 0], g).rotation.x = Math.PI / 2; mesh(new THREE.TorusGeometry(0.8, 0.12, 6, 18), dk, [0, 1.5, 0], g).rotation.x = Math.PI / 2; mesh(new THREE.BoxGeometry(0.6, 0.5, 0.16), toon('#ffd84a'), [0, 1.5, 0.83], g); return g; };
const BOOT = [mkBoot(), mkBoot(), mkBoot()];
const sockM = new THREE.MeshToonMaterial({ gradientMap: grad, map: spriteTex((x, w, h) => { for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? '#e8402f' : '#ffffff'; x.fillRect(0, i * h / 8, w, h / 8 + 1); } }) });
const legM = []; for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 1, 10), sockM); l.castShadow = true; V[BOBI].root.add(l); legM.push(l); }
// rod + line
const rod1 = mesh(new THREE.CylinderGeometry(0.12, 0.17, 1, 7), woodD, null), rod2 = mesh(new THREE.CylinderGeometry(0.07, 0.12, 1, 7), woodD, null), fline = mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 5), new THREE.MeshBasicMaterial({ color: '#ffffff' }), null, G, false);
const bobber = mesh(new THREE.SphereGeometry(0.42, 12, 10), toon('#e8402f'), null);
function link(m, a, b) { const p = V3(...a), q = V3(...b), d = q.clone().sub(p); m.position.copy(p).add(q).multiplyScalar(0.5); m.scale.set(1, Math.max(0.01, d.length()), 1); m.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); }
const NSTR = 170, strI = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.07, 0.07, 1, 5), new THREE.MeshBasicMaterial({ color: '#fff3d6' }), NSTR); strI.frustumCulled = false; G.add(strI); let strN = 0;
const _l = new THREE.Object3D(); function str(a, b, w = 1) { if (strN >= NSTR) return; link(_l, a, b); _l.scale.x = _l.scale.z = w; _l.updateMatrix(); strI.setMatrixAt(strN++, _l.matrix); }
// sheep
const woolGeo = (() => { const gs = []; const rr = mulberry(9); for (let i = 0; i < 26; i++) { const y = 1 - 2 * (i + 0.5) / 26, r = Math.sqrt(1 - y * y), a = i * 2.4; const g = new THREE.IcosahedronGeometry(0.72 + rr() * 0.2, 1); g.translate(Math.cos(a) * r * 1.25, y * 1.05, Math.sin(a) * r * 1.7); gs.push(g); } const c = new THREE.SphereGeometry(1.35, 14, 10); c.scale(1, 0.9, 1.35); gs.push(c.toNonIndexed()); return mergeGeometries(gs.map(g => { const q = g.index ? g.toNonIndexed() : g; return q; })); })();
const sheepFace = spriteTex((x, w, h) => { x.fillStyle = '#4a3d48'; x.fillRect(0, 0, w, h); for (const e of [40, 88]) { x.fillStyle = '#fff'; x.beginPath(); x.arc(e, 52, 15, 0, 7); x.fill(); x.fillStyle = '#1a1218'; x.beginPath(); x.arc(e + 2, 54, 7, 0, 7); x.fill(); } x.strokeStyle = '#1a1218'; x.lineWidth = 5; x.lineCap = 'round'; x.beginPath(); x.moveTo(52, 92); x.quadraticCurveTo(64, 100, 76, 92); x.stroke(); });
const SHN = 12, SHEEP = []; for (let j = 0; j < SHN; j++) { const g = new THREE.Group(); G.add(g); mesh(woolGeo, toon('#fffdf6', { emissive: '#3a3a44' }), [0, 2.2, 0], g); const hd = new THREE.Group(); hd.position.set(0, 2.9, 2.35); g.add(hd); const dm = toon('#4a3d48'); const h = mesh(new THREE.SphereGeometry(0.92, 16, 12), dm, [0, 0, 0], hd); h.scale.set(0.9, 1.05, 1); const fc = new THREE.Mesh(new THREE.SphereGeometry(0.95, 16, 12, Math.PI / 2 - 0.85, 1.7, Math.PI / 2 - 0.75, 1.5), new THREE.MeshToonMaterial({ map: sheepFace, gradientMap: grad })); fc.scale.set(0.9, 1.05, 1); hd.add(fc); for (const s of [-1, 1]) { const e = mesh(new THREE.SphereGeometry(0.36, 8, 6), dm, [s * 0.98, 0.25, -0.1], hd); e.scale.set(1.4, 0.6, 0.7); } mesh(new THREE.IcosahedronGeometry(0.7, 1), toon('#fffdf6'), [0, 0.9, -0.3], hd); const lg = []; for (const s of [-0.75, 0.75]) for (const z of [-1.1, 1.1]) { const pv = new THREE.Group(); pv.position.set(s, 1.3, z); g.add(pv); mesh(new THREE.CylinderGeometry(0.24, 0.24, 1.3, 8), dm, [0, -0.65, 0], pv); lg.push(pv); } SHEEP.push({ g, hd, lg }); }
// fish (nose = +x)
function mkFish(c1, c2, sc) { const g = new THREE.Group(); G.add(g); const b = mesh(new THREE.SphereGeometry(1, 18, 12), toon(c1), [0, 0, 0], g); b.scale.set(1.45, 0.95, 0.6); const bl = mesh(new THREE.SphereGeometry(0.9, 16, 10), toon(c2), [0.1, -0.25, 0], g); bl.position.y = -0.3; bl.scale.set(1.3, 0.8, 0.64); const tl = new THREE.Group(); tl.position.set(-1.35, 0, 0); g.add(tl); const tg = new THREE.ConeGeometry(0.85, 1.2, 4); tg.rotateZ(-Math.PI / 2); tg.scale(1, 1, 0.25); mesh(tg, toon(c1), [-0.45, 0, 0], tl); const fins = []; for (const s of [-1, 1]) { const pv = new THREE.Group(); pv.position.set(0.15, 0.05, s * 0.5); g.add(pv); const f = mesh(new THREE.SphereGeometry(0.75, 12, 8), toon(c2), [-0.25, 0, s * 0.7], pv); f.scale.set(0.55, 0.12, 1); fins.push(pv); const e = mesh(new THREE.SphereGeometry(0.34, 12, 10), new THREE.MeshBasicMaterial({ color: '#fff' }), [0.78, 0.32, s * 0.42], g, false); const p = mesh(new THREE.SphereGeometry(0.17, 10, 8), new THREE.MeshBasicMaterial({ color: '#1a1218' }), [0.9, 0.34, s * 0.68], g, false); e.userData.p = p; } const d = mesh(new THREE.ConeGeometry(0.5, 0.9, 4), toon(c1), [-0.1, 1.0, 0], g); d.scale.z = 0.25; const lip = mesh(new THREE.TorusGeometry(0.2, 0.09, 6, 12), toon('#ff9a8a'), [1.42, -0.05, 0], g); lip.rotation.y = Math.PI / 2; g.scale.setScalar(sc); return { g, tl, fins, sc }; }
const FCOL = [['#ff8a2a', '#ffd98a'], ['#e8402f', '#ffc0a0'], ['#ffd21a', '#fff3b0'], ['#8a5ad0', '#e0c8ff'], ['#2fae9a', '#c0fff0'], ['#ff6fa0', '#ffd6e6']];
const FISH = []; for (let j = 0; j < 11; j++) FISH.push(mkFish(...FCOL[j % 6], j ? 1.05 : 2.0));
const HF = mkFish('#ff8a2a', '#ffe0a0', 1.35); { const lid = toon('#e0701a'); for (const s of [-1, 1]) { const b = mesh(new THREE.SphereGeometry(0.38, 12, 8, 0, 7, 0, 1.35), lid, [0.78, 0.34, s * 0.43], HF.g, false); b.rotation.set(s * 0.45, 0, -0.2); } }
const frod = mesh(new THREE.CylinderGeometry(0.07, 0.11, 1, 6), woodD, null), bait = new THREE.Group(); G.add(bait); { mesh(new THREE.BoxGeometry(1.9, 0.4, 1.9), toon('#f2cf92'), [0, 0.5, 0], bait); mesh(new THREE.BoxGeometry(2.1, 0.2, 2.1), toon('#6fd04a'), [0, 0.2, 0], bait); mesh(new THREE.BoxGeometry(1.95, 0.25, 1.95), toon('#ff8f7a'), [0, 0, 0], bait); mesh(new THREE.BoxGeometry(1.9, 0.4, 1.9), toon('#f2cf92'), [0, -0.3, 0], bait); }
// bed
const bed = new THREE.Group(); G.add(bed); { mesh(new THREE.BoxGeometry(5.2, 0.8, 8.4), wood, [0, 0, 0], bed); mesh(new THREE.BoxGeometry(5.4, 3.4, 0.6), woodD, [0, 1.0, -4.3], bed); mesh(new THREE.BoxGeometry(5.4, 1.6, 0.6), woodD, [0, 0.3, 4.3], bed); for (const s of [-2.4, 2.4]) for (const z of [-4.1, 4.1]) mesh(new THREE.CylinderGeometry(0.3, 0.3, 2, 8), woodD, [s, -1, z], bed); mesh(new RoundedBoxGeometry(4.8, 0.9, 7.8, 3, 0.3), toon('#fff'), [0, 0.7, 0], bed); mesh(new RoundedBoxGeometry(3.6, 0.8, 1.9, 3, 0.35), toon('#dfeaff'), [0, 1.35, -3.0], bed); const bk = mesh(new RoundedBoxGeometry(5.3, 1.9, 4.9, 4, 0.6), toon('#e8402f'), [0, 1.6, 1.5], bed); for (let i = 0; i < 6; i++) mesh(new RoundedBoxGeometry(1.25, 0.12, 1.25, 2, 0.05), toon(i % 2 ? '#ffd84a' : '#fff'), [-1.5 + (i % 3) * 1.5, 2.56, 0.6 + Math.floor(i / 3) * 1.7], bed, false); }
// floating pond
const uT = { value: 0 };
const blob = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 44), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT }, vertexShader: `#include <common>
  #include <logdepthbuf_pars_vertex>
  uniform float uT; varying vec3 vN; varying vec3 vV; void main(){ vec3 p = position; float w = sin(p.x*4.+uT*3.1)*.5+sin(p.y*5.-uT*2.6)*.5+sin(p.z*4.5+uT*3.7)*.5; p *= 1. + .045*w; vec4 mv = modelViewMatrix*vec4(p,1.); vN = normalize(normalMatrix*normalize(position+ .06*vec3(cos(p.x*9.+uT*3.),cos(p.y*8.-uT*2.),cos(p.z*9.+uT*3.)))); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv;
  #include <logdepthbuf_vertex>
  }`, fragmentShader: `#include <common>
  #include <logdepthbuf_pars_fragment>
  varying vec3 vN; varying vec3 vV; void main(){
  #include <logdepthbuf_fragment>
  float f = 1.-max(0.,dot(vN,vV)); vec3 c = mix(vec3(.10,.45,.95), vec3(.30,.70,1.), smoothstep(.3,.55,f)); c = mix(c, vec3(.75,.93,1.), smoothstep(.66,.74,f)); float a = mix(.38,.62,smoothstep(.3,.6,f)); a = mix(a,.92,smoothstep(.66,.74,f)); vec3 L = normalize(vec3(-.45,.65,.6)); float s = step(.955,dot(vN,L)); c = mix(c, vec3(1.), s); a = max(a, s*.95); gl_FragColor = vec4(c,a);
  #include <colorspace_fragment>
  }` })); blob.renderOrder = 5; G.add(blob);
// clouds
const cloudM = toon('#ffffff', { emissive: '#aebccf' }), cloudGeo = new THREE.SphereGeometry(1, 16, 12); const mkCloud = (s, y, l, sc) => { const g = new THREE.Group(); g.position.set(s, y, l); for (const p of [[0, 0, 0, 1], [-1.15, -0.15, 0.1, 0.75], [1.2, -0.12, 0, 0.8], [0.5, 0.5, -0.1, 0.75], [-0.55, 0.42, 0.1, 0.68], [2.05, -0.3, 0, 0.5], [-1.95, -0.3, 0, 0.48]]) { const m = new THREE.Mesh(cloudGeo, cloudM); m.position.set(p[0], p[1], p[2]); m.scale.set(p[3], p[3] * 0.85, p[3]); g.add(m); } g.scale.setScalar(sc); G.add(g); return g; };
const cloudX = mkCloud(-10, 48, 18, 5);       // the one Tim flies through
const skyC = [[-46, 74, -40, 10], [40, 88, -60, 12], [-24, 100, -70, 11], [60, 66, 10, 8], [-64, 92, 20, 9], [14, 112, -90, 14], [34, 60, -80, 9], [-70, 58, -70, 11]].map(a => mkCloud(...a));
// the switch
const SW_ = new THREE.Group(); SW_.position.set(0, 600, 0); G.add(SW_); const lever = new THREE.Group();
{ const label = (s, col, w, h, fs, bg) => { const c = document.createElement('canvas'); c.width = 512; c.height = 512 * h / w; const x = c.getContext('2d'); if (bg) { x.fillStyle = bg; x.fillRect(0, 0, 512, c.height); } x.font = `${fs}px Lilita`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = col; x.fillText(s, 256, c.height / 2); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true })); };
  mesh(new RoundedBoxGeometry(16, 25, 2, 5, 1), toon('#f7f4ec'), [0, 0, 0], SW_); mesh(new RoundedBoxGeometry(6, 11, 1.2, 4, 0.5), toon('#c9ccd8'), [0, 0, 0.8], SW_); mesh(new THREE.BoxGeometry(4, 8.6, 0.5), toon('#5a5d6c'), [0, 0, 1.35], SW_);
  SW_.add(lever); lever.position.set(0, 0, 1.2); mesh(new RoundedBoxGeometry(3.2, 3.4, 6.4, 4, 0.7), toon('#ff5a4a'), [0, 0, 2.6], lever);
  const on = label('ON', '#22a04a', 8, 4, 220); on.position.set(0, 8.6, 1.06); SW_.add(on); const off = label('OFF', '#d8342c', 8, 4, 220); off.position.set(0, -8.6, 1.06); SW_.add(off);
  mesh(new RoundedBoxGeometry(22, 6, 1.6, 4, 0.8), toon('#3a3e5a'), [0, 16.6, 0], SW_); const gl = label('GRAVITY', '#ffd84a', 20, 5, 118); gl.position.set(0, 16.6, 0.86); SW_.add(gl);
  for (const s of [-1, 1]) for (const y of [-1, 1]) { const b = mesh(new THREE.CylinderGeometry(0.6, 0.6, 0.4, 12), toon('#a9adba'), [s * 6.6, y * 11, 1.1], SW_); b.rotation.x = Math.PI / 2; } }
const swClouds = [[-13, 583, -5, 8], [12, 580, 2, 9], [0, 576, 8, 8], [-30, 612, -50, 8], [30, 626, -60, 9], [26, 596, -30, 6]].map(a => mkCloud(...a));
const hand = new THREE.Group(); G.add(hand); const fingers = [];
{ const sk = toon('#ffc79a'), nail = toon('#ffe6d6'), slv = toon('#f4f4ff'), slv2 = toon('#6c5ce7'); const add = (geo, m, p, s, par = hand) => { const q = new THREE.Mesh(geo, m); q.position.set(...p); if (s) q.scale.set(...s); par.add(q); return q; }; const sp = new THREE.SphereGeometry(1, 22, 16);
  add(sp, sk, [0, 15, 0], [8, 6.5, 5]); add(new THREE.CylinderGeometry(4.2, 5, 14, 20), sk, [0, 24, 0]); add(new THREE.CylinderGeometry(6.6, 6.2, 5, 24), slv, [0, 30, 0]); add(new THREE.CylinderGeometry(7.6, 6.4, 120, 24), slv2, [0, 92, 0]);
  for (let i = 0; i < 5; i++) { const th = i === 4; const pv = new THREE.Group(); pv.position.set(th ? -6.5 : -5.4 + i * 3.6, th ? 16 : 12, th ? -1 : 0); hand.add(pv); const L = th ? 9 : [11.5, 11.2, 10.6, 9.2][i]; const R0 = th ? 2.0 : 1.75; add(new THREE.CapsuleGeometry(R0, L * 0.5, 6, 14), sk, [0, -L * 0.3, 0], null, pv); const p2 = new THREE.Group(); p2.position.y = -L * 0.62; pv.add(p2); add(new THREE.CapsuleGeometry(R0 * 0.95, L * 0.42, 6, 14), sk, [0, -L * 0.25, 0], null, p2); add(sp, nail, [0, -L * 0.46, R0 * 0.72], [R0 * 0.62, R0 * 0.8, R0 * 0.3], p2); if (th) { pv.rotation.set(0.9, 0, 0.6); p2.rotation.x = 0.8; } else if (i) { pv.rotation.x = 1.15; p2.rotation.x = 1.75; } else { pv.rotation.x = 0.06; p2.rotation.x = 0.04; } fingers.push({ pv, p2 }); } }
const hookM = mesh(new THREE.TorusGeometry(0.35, 0.09, 6, 14, 4.4), toon('#d5dae4'), null);
const streaks = []; for (let i = 0; i < 26; i++) { const m = mesh(new THREE.BoxGeometry(0.16, 9, 0.16), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.75 }), null, G, false); streaks.push(m); }

// ---------- particle pools ----------
const CRN = 620; const crumbI = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), toon('#ffffff'), CRN); crumbI.frustumCulled = false; crumbI.castShadow = true; scene.add(crumbI);
const dropI = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#ffffff' }), CRN); dropI.frustumCulled = false; scene.add(dropI);
for (let i = 0; i < CRN; i++) { crumbI.setColorAt(i, C('#fff')); dropI.setColorAt(i, C('#fff')); }
const DCOL = [C('#8a5a36'), C('#7a4b2a'), C('#7fd35a')], WA = [C('#56b6ff'), C('#8fd4ff'), C('#dff4ff'), C('#2f8fe0')], SNZ = [C('#d8ffe0'), C('#ffffff'), C('#bff0c8')];
const puffs = []; for (let i = 0; i < 120; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshToonMaterial({ color: '#e8d4b0', gradientMap: grad, transparent: true, depthWrite: false })); scene.add(m); puffs.push(m); }
const sprites = []; for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex, depthTest: false })); s.renderOrder = 12; scene.add(s); sprites.push(s); }
// [t, [s,y,l], n, speed, up, size, colors, life, water?]
const BURSTS = [[9.0, [-1.5, 0.5, 1.2], 26, 5, 11, 0.3, WA, 0.9, 1], [10.05, [-1.5, 0.5, 1.2], 26, 5, 11, 0.3, WA, 0.9, 1], [13.75, [BS, DY, 0.5], 12, 7, 5, 0.22, DCOL, 0.6], [14.4, [BS, DY, 0.5], 12, 7, 5, 0.22, DCOL, 0.6], [15.25, [BS, DY, 0.5], 26, 9, 8, 0.25, DCOL, 0.7],
  [T_PLAND, [0, 1, 0], 220, 26, 34, 0.75, WA, 1.6, 1], [T_PLAND + 0.1, [0, 1, 0], 90, 15, 40, 0.7, WA, 1.6, 1], [T_HLAND, [27, 0.5, 8], 90, 18, 16, 0.7, DCOL, 1.3], [T_FISH, [-1.5, 0.4, 1.2], 40, 6, 13, 0.35, WA, 1.0, 1]];
const PUFFS = [[T_HLAND, [27, 0, 6], 20, 15, 3.4, '#d9c39a'], [15.25, [BS, DY, 0], 10, 6, 0.8, '#e8d4b0'], [T_MH, [27, 0, 6], 18, 11, 2.2, '#cbb08c'], [T_SPLAT, [0, 64, 6.5], 10, 6, 1.3, '#ffffff']];

// ---------- crowd ----------
const cr = mulberry(7); const CR_ = (a, b) => a + (b - a) * cr();
const TSL = D.trees.map(t => { const [x, z] = P(...t); return [x * U.x + z * U.z, x * A.x + z * A.z]; });
const inField = (s, l, m = 1) => { const p = SL(s, l); const [x0, z0] = P(D.field[0], D.field[1]), [x1, z1] = P(D.field[2], D.field[3]); return p.x > x0 - m && p.x < x1 + m && p.z > z0 - m && p.z < z1 + m; };
const free = (s, l) => HSL.every((h, k) => Math.hypot(s - h[0], l - h[1]) > 8.4) && TSL.every(h => Math.hypot(s - h[0], l - h[1]) > 3.4) && Math.hypot(s, l) > 21 && !inField(s, l, 2) && !(Math.abs(s - 1) < 9 && l > 14 && l < 32) && !(s < -15 && s > -30 && Math.abs(l) < 5);
const CW = [], CROWD = []; for (let i = 0; i < N; i++) if (!SPECIAL.includes(i)) CROWD.push(i);
CROWD.forEach((i, k) => { const c = CW[i] = { k, ph: CR_(0, 9), v: CR_(1.7, 2.6), t0: T_LIFT + CR_(0, 0.7), rv: CR_(0.1, 0.4) * (cr() < 0.5 ? -1 : 1), rz: CR_(0.08, 0.35) * (cr() < 0.5 ? -1 : 1) }; let g = 0; do { c.a = k < 60 ? [CR_(-40, 40), CR_(-30, 58)] : [CR_(-85, 85), CR_(-80, 80)]; g++; } while ((!free(...c.a) || CROWD.slice(0, k).some(j => Math.hypot(CW[j].a[0] - c.a[0], CW[j].a[1] - c.a[1]) < 3.6)) && g < 500);
  c.b = c.a; for (let j = 0; j < 30; j++) { const b = [c.a[0] + CR_(-14, 14), c.a[1] + CR_(-14, 14)]; let ok = true; for (let q = 1; q <= 6; q++) if (!free(lerp(c.a[0], b[0], q / 6), lerp(c.a[1], b[1], q / 6))) ok = false; if (ok) { c.b = b; break; } }
  const n = 72, o = k < n, m = o ? n : CROWD.length - n, q = o ? k : k - n; const y = 1 - 2 * (q + 0.5) / m, r = Math.sqrt(1 - y * y), a = q * 2.39996; const S = o ? 1 : 0.55; c.clu = [Math.cos(a) * r * 17 * S, y * 13 * S, Math.sin(a) * r * 14 * S];
  if (k < 48) { let h = 0; do { const a2 = CR_(0, 6.283), r2 = Math.sqrt(cr()) * 14; c.w = [Math.cos(a2) * r2, Math.sin(a2) * r2]; h++; } while (((c.w[0] < -4 && Math.abs(c.w[1]) < 5) || Math.hypot(c.w[0] + 4.5, c.w[1] - 8) < 4 || Math.hypot(c.w[0] - 2, c.w[1] - 8.5) < 4 || Math.hypot(c.w[0] - 8.5, c.w[1] - 1) < 5.5 || CROWD.slice(0, k).some(j => CW[j].w && Math.hypot(CW[j].w[0] - c.w[0], CW[j].w[1] - c.w[1]) < 2.5)) && h < 300); c.ts = T_PLAND + 0.35 + cr() * 1.55; } });
const base = () => ({ s: 0, l: 0, y: 0, h: FW(Math.PI / 2), w: 0, sp: 0, rx: 0, rz: 0, fk: null, pose: null, bub: null, vis: true, sit: false });
const face0 = (o, s = 0, l = 0) => { o.h = FW(Math.atan2(l - o.l, s - o.s)); };
const walkAt = (c, t) => { const L = Math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]); if (L < 1) return { s: c.a[0], l: c.a[1], h: c.ph, sp: 0 }; const T = L / 3.6, per = 2 * (T + 1.2), q = (t + c.ph * 3) % per, fwd = q < per / 2, k = clamp((fwd ? q : q - per / 2) / T, 0, 1), a = fwd ? c.a : c.b, b = fwd ? c.b : c.a; return { s: lerp(a[0], b[0], k), l: lerp(a[1], b[1], k), h: Math.atan2(b[1] - a[1], b[0] - a[0]), sp: k < 1 ? 3.6 : 0 }; };
// ---------- the balloon cluster ----------
const RISE = t => { const a = Math.max(0, t - T_POP); return a * 2.2 + a * a * 2.4; };
const CLY = 41; const sway = t => [Math.sin(t * 0.9) * 1.6, Math.sin(t * 1.3 + 1) * 0.6];
const cluPos = (c, t) => { const [a, b] = sway(t); return [BS + c.clu[0] + a, CLY + c.clu[1] + b + RISE(t) + Math.sin(t * 2 + c.ph) * 0.5, c.clu[2]]; };
const HANG = 120;       // altitude of the "uh oh" shot
function fallIntoPond(o, w, ts, t, i) { const x = ts - t; o.s = w[0]; o.l = w[1]; if (x > 0) { o.y = 2 + x * 58; o.pose = 'panic'; o.fk = 'scared'; o.rx = x * 5 + i; if (x > 1.1) o.vis = false; } else { o.y = -2.35 - 2.2 * Math.sin(clamp(-x / 0.5, 0, 1) * Math.PI) + 0.15 * Math.sin(t * 3 + i); o.fk = -x < 0.9 ? 'swirl' : (t + i) % 3 < 0.15 ? 'blink' : 'blank'; } o.ts = ts; }
function crowd(i, t) {
  const c = CW[i], o = base(); const bl = (t + c.ph) % 3.3 < 0.13;
  if (t < c.t0) { const q = walkAt(c, Math.min(t, 19.5)); o.s = q.s; o.l = q.l; o.h = FW(q.h); if (t < 19.5) { o.sp = q.sp; o.w = t * 6.5; } else { if (t > 21) { face0(o, 4, 25); o.fk = bl ? 'blink' : 'blank'; } if (t > T_LIFT) o.fk = 'scared'; } return o; }
  if (t < T_HOLD) { const q = walkAt(c, 19.5), a = t - c.t0; o.s = q.s * (1 + a * 0.004); o.l = q.l * (1 + a * 0.004); o.y = Math.min(c.v * a * ss(0, 0.9, a) * (t < 25.1 ? 3.1 : 1.15), 84) + Math.sin(t * 1.4 + c.ph) * 0.4; o.h = FW(q.h + a * 0.12); if (a < 1.2) { o.h = FW(Math.atan2(25 - q.l, 4 - q.s)); } else if (c.k % 2) o.h = FW(Math.PI / 2 + Math.sin(c.ph) * 0.9); const e = ss(0.3, 3, a); o.rx = c.rv * a * e; o.rz = c.rz * a * e; const m = c.k % 4; o.pose = m === 0 ? 'panic' : m === 1 ? 'swim' : m === 2 ? 'float' : 'panic'; o.fk = bl ? 'blink' : m === 0 ? 'scared' : m === 1 ? 'happy' : m === 2 ? 'blank' : 'scared'; return o; }
  if (t < 78) { [o.s, o.y, o.l] = cluPos(c, t); o.h = FW(Math.PI / 2 + Math.sin(c.ph * 2) * 0.9); o.rz = Math.sin(t * 1.5 + c.ph) * 0.18; const m = c.k % 3; o.pose = m ? 'float' : 'cheer'; o.fk = bl ? 'blink' : m === 1 ? 'blank' : 'happy'; if (t > T_POP) { o.fk = 'scared'; o.pose = 'panic'; } o.str = 1; return o; }
  if (t < 84.4) { const f = t > T_FALL ? 45 * (t - T_FALL) ** 2 * 1.6 : 0; o.vis = c.k % 2 === 0; o.s = c.clu[0] * 2.1; o.l = -52 + c.clu[2]; o.y = HANG - 1 + c.clu[1] * 2.7 - f + (f ? 0 : Math.sin(t * 2 + c.ph) * 0.4); o.h = FW(Math.PI / 2 + Math.sin(c.ph) * 0.4); o.fk = bl ? 'blink' : 'blank'; o.pose = f ? 'panic' : 'float'; if (f) o.fk = 'scared'; if (t > 83.55) { const y = (c.ph * 31 + (t - 83.55) * 46) % 100 - 50; o.s = c.clu[0] * 1.6; o.y = HANG + y; o.l = -20 + c.clu[2]; o.rx = t * 4 + c.ph; o.vis = true; } return o; }
  if (t < 90.5) { if (c.w) { fallIntoPond(o, c.w, c.ts, t, i); o.h = FW(Math.PI / 2 + Math.sin(c.ph) * 0.6); if (t > 86.8) { face0(o, 27, 10); o.fk = bl ? 'blink' : 'blank'; } } else { [o.s, o.l] = c.a; if (t < 86.8 || (Math.abs(o.s - 22) < 15 && o.l > 12)) { o.vis = false; return o; } face0(o, 27, 10); o.fk = c.k % 2 ? 'swirl' : 'blank'; } return o; }
  const q = walkAt(c, t); o.s = q.s; o.l = q.l; o.h = FW(q.h); o.sp = q.sp; o.w = t * 6.5; return o;
}
// ---------- houses ----------
const HF_ = HSL.map((h, k) => ({ t0: T_LIFT + 0.9 + HR[k + 40] * 3.4, v: 1.5 + HR[k + 90] * 1.0, a: (HR[k + 140] - 0.5) * 0.06, b: (HR[k + 190] - 0.5) * 0.06 }));
const CLH = { [MH]: [1, 22, 2], 2: [-13, 17, -4], 7: [14, 15, -5] }; const SPH = 5;
// returns {s,y,l,ry,rx,rz,sq,vis} ; ry null = keep own yaw
function houseAt(k, t) {
  const [s, l] = HSL[k], o = { s, l, y: 0, ry: k === MH ? 0 : null, rx: 0, rz: 0, sq: 1, vis: true };
  if (k === SPH && t >= 41.6 && t < 43.4) { const x = t - T_SPLAT; o.s = 0; o.y = 58; o.l = 0; o.ry = 0; o.rx = x > 0 ? -0.16 * Math.exp(-x * 2) * Math.sin(x * 9) - 0.1 * ss(0, 0.2, x) : 0; return o; }
  if (t >= 84.4) { if (k === MH) { const x = t - T_HLAND; o.rz = Math.PI; o.ry = 0.12; o.y = 10.6 + Math.max(0, -x * 62); if (x > 0) o.sq = 1 - 0.28 * Math.exp(-x * 5) * Math.cos(x * 17); if (t < 86.8) o.vis = false; } return o; }
  if (t >= 78) { o.vis = false; return o; }
  if (t >= T_HOLD) { const c = CLH[k]; if (!c) { o.vis = false; return o; } const [a, b] = sway(t); o.s = BS + c[0] + a; o.y = CLY + c[1] + b + RISE(t) + Math.sin(t * 1.1 + k) * 0.4; o.l = c[2]; o.ry = k === 2 ? 0.3 : k === 7 ? -0.3 : 0; o.rz = Math.sin(t * 0.9 + k) * 0.06; o.str = 1; return o; }
  if (k === MH) { if (t < T_MH) { if (t > T_MH - 0.8) o.rz = Math.sin(t * 50) * 0.012; return o; } const x = t - T_MH; if (t >= 66.4) { const p = ss(66.5, 67.9, t); o.s = lerp(14, 9, p); o.y = lerp(64, 15, p) + Math.sin(t * 2) * 0.3; o.l = 0; o.rz = -0.2 + 0.12 * Math.sin(t * 3); o.ry = 0.1; return o; } o.y = 1.1 * x ** 1.75; o.rz = Math.sin(x * 1.2) * 0.1 * ss(0, 1, x); o.rx = Math.sin(x * 0.9) * 0.05; return o; }
  const f = HF_[k], x = t - f.t0; if (x < 0) { if (x > -0.6) o.rz = Math.sin(t * 50) * 0.01; return o; } o.y = Math.min(f.v * x * ss(0, 2, x), 95); o.rx = f.a * x; o.rz = f.b * x; return o;
}
// ---------- rod, line, catches ----------
const hold = t => t >= T_HOLD && t < 80;
const ROD = t => { // [hand, mid, tip]
  if (t < 57.2) { const b = t > 8.1 && t < 11.6 ? 0.6 * Math.abs(Math.sin(t * 5)) * (t < 8.6 ? 1 : 0.25) : 0; return [[BS + 1.5, DY + 1.9, 1.1], [BS + 4.2, DY + 4.2 - b * 0.4, 1.2], [BS + 6.5, DY + 5.6 - b, 1.2]]; }
  if (t < 60.4) return [[BS + 1.4, DY + 1.9, 1.0], [BS + 2.7, DY + 5, 0.9], [BS + 3.6, DY + 7.8, 0.8]];
  if (t < 62) { const a = lerp(2.5, 0.75, ss(T_CAST - 0.12, T_CAST + 0.1, t)); const h = [BS + 1.0, DY + 2.6, 0.9]; return [h, [h[0] + Math.cos(a) * 3.5, h[1] + Math.sin(a) * 3.5, 0.9], [h[0] + Math.cos(a) * 6.8, h[1] + Math.sin(a) * 6.8, 0.9]]; }
  if (t < T_HOLD) { const b = t > 66.4 ? 1 : 0.3; const j = Math.sin(t * 26) * 0.12 * (b > 0.5 ? 2 : 1); return [[BS + 1.2, DY + 2.2, 1.0], [BS + 3.1, DY + 5.2 + j, 1.0], [BS + 5.0 + b * 1.2, DY + 7.0 + b * 1.4 + j, 0.8]]; }
  const b = t > 91 && t < 93.2 ? 0.5 * Math.abs(Math.sin(t * 7)) + (t < T_FISH ? 1.3 : 0) : 0; return [[BS + 1.5, DY + 1.9, 1.1], [BS + 4.2, DY + 4.2 - b * 0.4, 1.2], [BS + 6.5, DY + 5.6 - b, 1.2]]; };
const yank = (t, t0, p, T = 0.4) => { const k = 1 - (1 - clamp((t - t0) / T, 0, 1)) ** 3; const b = t > t0 + T ? Math.sin((t - t0 - T) * 14) * Math.exp(-(t - t0 - T) * 5) * 1.0 : 0; return [lerp(p[0] + 9, p[0], k), lerp(p[1] + 30, p[1], k) + b, p[2]]; };
const CT = [3.2, 9.5, 0.5];
const surfLine = t => [BS + 6.6, t >= 32 && t < 84 ? 1.1 : 0.35 + Math.sin(t * 3) * 0.08, 1.2];
function lineEnd(t) {
  if (t >= 8.1 && t < 10.0) { const k = ss(8.85, 9.25, t); return [BS + 6.6, lerp(0.2, DY + 3.4, k) + Math.sin(t * 3) * 0.05, 1.2]; }
  if (t >= 10.0 && t < 13.2) { const k = ss(9.95, 10.2, t); return [BS + 6.6, lerp(0.2, DY + 3.4, k), 1.2]; }
  if (t >= 57.2 && t < 60.4) { const r = ROD(t)[2]; return [r[0] + Math.sin(t * 3) * 0.2, r[1] - 3.2, r[2]]; }
  if (t >= 60.4 && t < 62) { const r = ROD(t)[2]; if (t < T_CAST) return [r[0] - 1, r[1] - 2.5, r[2]]; const a = t - T_CAST; return [r[0] + a * 8, r[1] + a * 75, r[2] - a * 3]; }
  if (t >= 62 && t < 62.85) { const p = yank(t, 62.1, CT); return [p[0], p[1] + 2.6, p[2]]; }
  if (t >= 62.85 && t < 63.8) { const p = yank(t, 62.95, CT); return [p[0], p[1] + 3.4, p[2]]; }
  if (t >= 63.8 && t < 66.4) { const r = ROD(t)[2]; const k = ss(63.85, 64.2, t); if (t > T_TOSS) return [r[0], r[1] - 3, r[2]]; return [lerp(r[0] + 5, r[0], k), lerp(r[1] + 22, r[1] - 2.4, k), r[2]]; }
  if (t >= 66.4 && t < T_HOLD) { const h = houseAt(MH, t); return [h.s - 5, h.y + 0.6, h.l + 4]; }
  if (t >= T_FISH && t < 94.35) { const k = ss(T_FISH, T_FISH + 0.35, t); return [BS + 6.6, lerp(0.2, DY + 4.2, k), 1.2]; }
  if (t >= 94.35) { const r = ROD(t)[2]; return [r[0] + Math.sin(t * 4) * 0.3, r[1] - 2.6, r[2]]; }
  return surfLine(t);
}
// ---------- heroes ----------
const ROW = 14;
function bob(t) {
  const o = base(), bl = t % 2.7 < 0.12; o.s = BS; o.y = DY; o.l = 0; o.h = FW(0.62);
  if (t < 13.2) { o.sit = true; o.pose = 'hold1'; o.fk = bl ? 'blink' : 'calm'; if (t > 8.1) o.fk = t < 9.0 ? 'star' : 'blank'; if (t > 11.6) o.fk = bl ? 'blink' : 'blank'; if (t > 10 && t < 11.6) o.h = FW(0.8); return o; }
  if (t < 15.9) { o.h = FW(1.1); o.fk = 'happy'; if (t > 14.9 && t < 15.25) o.y += 2.2 * Math.sin((t - 14.9) / 0.35 * Math.PI); o.step = t; return o; }
  if (t < 57.2) { o.sit = true; o.pose = 'hold1'; o.fk = bl ? 'blink' : 'calm'; if (t > 52) { o.fk = (t % 1.4) < 0.7 ? 'happy' : 'calm'; o.hz = Math.sin(t * 5) * 0.16; o.notes = 1; } return o; }
  if (t < 60.4) { o.h = FW(1.15); o.pose = 'hold1'; if (t < 58.5) { o.look = 1.25; o.fk = t < 57.6 ? 'calm' : 'scared'; o.bub = '!'; o.bt = t - 57.65; } else { o.look = 0; o.h = FW(0.9); o.fk = t < 59.1 ? 'blank' : 'angry'; } return o; }
  if (t < 62) { o.h = FW(0.7); o.look = 1.0; o.fk = 'angry'; o.pose = 'cast'; return o; }
  if (t < 66.4) { o.h = FW(0.55); o.look = 0.4; o.pose = 'reel'; o.fk = t > 64.25 ? (bl ? 'blink' : 'blank') : 'angry'; if (t > T_TOSS) { o.pose = 'toss'; o.tt = t - T_TOSS; } return o; }
  if (t < T_HOLD) { const p = ss(66.5, 67.9, t); o.s = BS + 0.3 + Math.sin(t * 22) * 0.05; o.h = FW(0.5); o.pose = 'reel'; o.fk = 'strain'; o.rx = -0.38; o.look = 0.4; return o; }
  if (t < 78) { const a = t - T_POP; o.h = FW(Math.PI / 2 - 0.1); o.pose = 'hang'; o.fk = t < 72.4 ? (bl ? 'blink' : t < 70.2 ? 'strain' : 'star') : t < T_POP ? 'strain' : 'scared'; o.stretch = 0.12 + 0.2 * ss(72.4, T_POP, t) * (a < 0 ? 1 : 0); o.y = DY + RISE(t); o.leg = t > 72.4 ? 0.35 + 0.75 * ss(73.6, T_POP, t) : 0; if (a > 0) o.leg = 0.9; if (t > 73 && a < 0) o.y += 0.35 * ss(73.6, T_POP, t); if (a > 0) o.kick = 1; return o; }
  if (t < 84.4) { o.s = 0; o.l = ROW; const f = t > T_FALL ? 72 * (t - T_FALL) ** 2 : 0; o.y = HANG - f + Math.sin(t * 2) * 0.2; o.h = FW(Math.PI / 2); o.pose = f ? 'panic' : 'float'; o.fk = t < 81.5 ? (t % 1.3 < 0.12 ? 'blink' : 'happy') : t % 0.9 < 0.1 ? 'blink' : 'blank'; if (f) o.fk = 'scared'; o.leg = 0.7; if (t >= 83.55) { o.s = -3.4 + Math.sin(t * 9) * 0.3; o.y = HANG - 4 + Math.sin(t * 13) * 0.5; o.rz = Math.sin(t * 7) * 0.5; o.kick = 1; } return o; }
  if (t < 86.8) { fallIntoPond(o, [-4.5, 8.5], 85.3, t, 0); o.h = FW(Math.PI / 2); return o; }
  if (t < 90.5) { fallIntoPond(o, [-4.5, 8.5], 85.3, t, 0); face0(o, 27, 8); o.fk = bl ? 'blink' : 'blank'; return o; }
  o.sit = true; o.pose = 'hold1'; o.fk = bl ? 'blink' : 'calm'; o.leg = 0.3; if (t > 91.0) o.fk = 'scared'; if (t > T_FISH + 0.2) o.fk = 'star'; if (t > 94.6) { o.look = 1.2; o.fk = 'sad'; } if (t > T_BONK) { o.look = 0; o.fk = t < 97.9 ? 'swirl' : 'blank'; o.stars = t < 97.9; o.squash = 0.9 * Math.exp(-(t - T_BONK) * 6); } if (t > 95.6) o.h = FW(1.0); return o;
}
function tim(t) {
  const o = base(), bl = (t + 1.3) % 2.7 < 0.12; o.s = -13; o.y = DY; o.l = 0.6; o.h = FW(0.7); o.fk = bl ? 'blink' : 'calm';
  if (t < 11.6) { if (t > 5.6 && t < 7.2) { o.pose = 'wave'; o.h = FW(1.2); o.fk = 'happy'; } if (t > 8.1) o.fk = t > 9.2 ? 'happy' : 'star'; return o; }
  if (t < 13.2) { o.sit = true; o.rx = -0.3 + Math.sin(t * 9) * 0.12; o.h = FW(1.35); o.l = 0.9; o.s = -13.2; o.pose = 'belly'; o.foot = 1; o.fk = 'laugh'; o.hz = Math.sin(t * 18) * 0.12; return o; }
  if (t < 19.9) { if (t < 16) o.fk = 'happy'; return o; }
  if (t < 25.1) { o.s = -3.2; o.y = 0; o.l = 25; o.h = FW(0.45); o.fk = bl ? 'blink' : t < 21.2 ? 'calm' : 'blank'; o.look = t > 21.4 ? 0.5 * ss(21.4, 22.4, t) * 2.2 : 0; if (t > 21.2) { o.bub = '?'; o.bt = t - 21.25; } const a = t - 23.1; if (a > 0) { o.bub = null; o.y = 2.6 * a * ss(0, 1, a); o.pose = 'swim'; o.fk = 'star'; o.look = 0; o.rx = 0.2 * a; } return o; }
  if (t < 39.9) { const a = t - 37; o.s = Math.sin(t * 0.9) * 0.8; o.l = 22; o.y = 46 + Math.sin(t * 1.5) * 0.5; o.h = FW(Math.PI / 2 - 0.25); o.rx = 0.45; o.pose = 'swim'; o.fk = t < 38.6 ? (bl ? 'blink' : 'star') : t < 39.0 ? 'blank' : 'pre'; if (t > 38.6) { o.pose = 'float'; o.rx = 0.2 - 0.35 * ss(39.0, 39.9, t); } if (t < 36.99) o.vis = false; return o; }
  if (t < 41.6) { const a = t - T_ACHOO; o.l = 18; o.h = FW(0.45); if (a < 0) { o.s = 9; o.y = 46; o.rx = -0.3 - 0.35 * ss(39.9, T_ACHOO, t); o.fk = 'pre'; o.pose = 'float'; } else { o.s = 9 - 38 * a; o.y = 46 + 4 * a; o.rx = 0.5 + a * 3; o.fk = 'achoo'; o.pose = 'trail'; } return o; }
  if (t < 43.4) { const x = t - T_SPLAT, k = clamp(1 + x / 0.16, 0, 1); o.h = FW(Math.PI / 2); o.s = -1; o.l = lerp(40, 5.6, k); o.y = 60.2 - Math.max(0, x - 0.5) * 1.6; o.pose = 'flat'; o.fk = 'swirl'; if (x > 0) { o.splat = 1; o.stars = 1; } if (k <= 0) o.vis = false; return o; }
  if (t < 62.0) { o.vis = false; return o; }
  if (t < 62.85) { [o.s, o.y, o.l] = yank(t, 62.1, CT); o.h = FW(Math.PI / 2 + 0.2); o.pose = 'panic'; o.fk = t < 62.5 ? 'scared' : 'star'; o.rz = Math.sin(t * 12) * 0.25; return o; }
  if (t < T_HOLD) { o.s = -14; o.l = 1; o.y = 8.5 + Math.sin(t * 2) * 0.4; o.h = FW(1.1); o.rz = Math.sin(t * 1.7) * 0.25; o.pose = 'wave'; o.fk = bl ? 'blink' : 'happy'; o.tie = [-13, 1.6, 2.6]; return o; }
  if (t < 78) { const [a, b] = sway(t); o.s = BS + 4.4 + a * 0.4; o.l = 5; o.y = 14.5 + b + RISE(t); o.h = FW(Math.PI / 2 + 0.2); o.pose = t > T_POP ? 'panic' : 'wave'; o.fk = t > T_POP ? 'scared' : bl ? 'blink' : 'star'; o.rz = Math.sin(t * 1.9) * 0.15; o.str = 1; return o; }
  if (t < 84.4) { o.s = -5.6; o.l = ROW; const a = t - T_FALL - 0.38, f = a > 0 ? 90 * a * a : 0; o.y = HANG + 0.2 - f + Math.sin(t * 2 + 1) * 0.2; o.h = FW(Math.PI / 2 - 0.05); o.pose = f ? 'panic' : 'float'; o.fk = t < 81.5 ? 'happy' : t > T_FALL ? 'sad' : t % 1.1 < 0.1 ? 'blink' : 'blank'; if (t > 82.2 && t < T_FALL) { o.h = FW(0.6); } if (t > T_FALL + 0.05 && !f) { o.h = FW(Math.PI / 2); o.pose = 'wave'; } if (t >= 83.55) { o.s = 3.2 + Math.sin(t * 8) * 0.3; o.y = HANG - 1 + Math.sin(t * 12 + 2) * 0.5; o.pose = 'panic'; o.fk = 'scared'; o.rz = -0.4 + Math.sin(t * 6) * 0.4; o.kick = 1; } return o; }
  if (t < 90.5) { fallIntoPond(o, [2, 9], 85.55, t, 1); o.h = FW(Math.PI / 2); if (t > 86.4) o.fk = 'laugh'; return o; }
  o.fk = bl ? 'blink' : 'calm'; o.l = 0.9; o.s = -12.8; if (t > T_FISH + 0.2) { o.fk = 'star'; o.pose = t < 93.2 ? 'cheer' : null; } if (t > 94.6) { o.look = 1.2; o.fk = 'scared'; o.h = FW(0.8); } if (t > T_BONK) { o.look = 0; o.fk = t < T_BONK + 0.5 ? 'blank' : 'laugh'; o.h = FW(0.6); if (t > T_BONK + 0.5) { o.pose = 'belly'; o.y += Math.abs(Math.sin(t * 12)) * 0.35; } } return o;
}
const hPt = (h, p) => { const m = new THREE.Euler(h.rx, h.ry ?? 0, h.rz, 'YXZ'); const v = V3(...p).applyEuler(m); return [h.s + v.x, h.y + v.y, h.l + v.z]; };
function mike(t) { const o = base(); const h = houseAt(MH, t), bl = t % 3 < 0.12;
  if (t < 24.6) { o.s = 24; o.l = 15; o.fk = bl ? 'blink' : t > 21 ? 'blank' : 'calm'; o.h = FW(t > 21 ? 2.6 : 1.6); const a = t - 23; if (a > 0) { o.y = a * 2.6; o.fk = 'scared'; o.pose = 'panic'; } return o; }
  if (t < T_HOLD) { [o.s, o.y, o.l] = hPt(h, [0.75, 7.9, 0.4]); o.h = FW(0.75); const fl = ss(25.4, 26.6, t); o.rz = -0.1 - fl * (0.95 + 0.1 * Math.sin(t * 3)); o.y += fl * 0.6; o.pose = 'hug'; o.fk = t < 26.3 ? (bl ? 'blink' : 'scared') : t < T_MH + 0.25 ? 'happy' : t < 28.4 ? 'blank' : 'scared'; if (t > 66.4) { o.rz = 0.5; o.fk = 'happy'; o.pose = 'cheer'; } o.kick = fl > 0.9; return o; }
  if (t < 78) { [o.s, o.y, o.l] = hPt(h, [0.4, 8.6, 0.9]); o.h = FW(Math.PI / 2); o.pose = 'cheer'; o.fk = t > T_POP ? 'scared' : 'happy'; return o; }
  if (t < 84.4) { o.s = 11.5; o.l = 6; const f = t > T_FALL ? 45 * 1.6 * (t - T_FALL) ** 2 : 0; o.y = HANG - 5 - f; o.fk = f ? 'scared' : bl ? 'blink' : 'blank'; o.pose = f ? 'panic' : 'float'; if (t > 83.55) o.vis = false; return o; }
  if (t < 88.15) { o.vis = false; return o; }
  o.s = 27; o.l = 6; o.y = 10.7 + (t < 88.5 ? -6 * (1 - ss(88.15, 88.3, t)) + 5 * Math.sin((t - 88.15) / 0.35 * Math.PI) : Math.abs(Math.sin(t * 5.5)) * 1.2); o.h = FW(Math.PI / 2 + 0.25); o.pose = t < 90.5 ? 'cheer' : 'wave'; o.fk = t < 90.5 ? 'star' : 'happy'; return o; }
// ---------- pond blob ----------
function blobAt(t) { if (t < T_POND - 0.3) return null; if (t < 32) { const x = t - T_POND, k = ss(0, 1.5, x); const r = lerp(14.5, 9.5, k); return { s: lerp(1, 4, k), y: lerp(0.3, 10, k) + Math.max(0, x - 1.2) * 4.5, l: 0, rx: r, ry: lerp(0.5, 9.2, k) }; } if (t < 34.6) return { s: 4, y: 34 + (t - 32) * 1.2, l: 0, rx: 9.6, ry: 9.2 }; if (t < 62) return { s: 22, y: 50 + (t - 34.6) * 1.6, l: -30, rx: 9.5, ry: 9.2 }; if (t >= 84.4 && t < T_PLAND + 0.05) { const x = T_PLAND - t; return { s: 0, y: 1 + Math.max(0, x) * 90, l: 0, rx: 10.5, ry: 11 }; } return null; }
function steve(t) { const o = base();
  if (t < 25.05) { o.s = 12; o.l = 22; o.h = FW(2.6); o.fk = t > 21 ? 'blank' : 'calm'; const a = t - 23.2; if (a > 0) { o.y = a * 2.4; o.fk = 'scared'; o.pose = 'panic'; } return o; }
  if (t >= 32 && t < 34.6) { const b = blobAt(t); o.s = b.s + Math.sin(t * 1.3) * 1.2; o.y = b.y - 3 + Math.sin(t * 2) * 0.8; o.l = b.l + 2; o.h = FW(Math.PI / 2 + Math.sin(t * 1.1) * 0.3); o.rz = Math.sin(t * 1.6) * 0.3; o.pose = 'swim'; o.fk = 'breath'; o.kick = 1; return o; }
  if (t >= 46.6 && t < 50.3) { const a = t - 46.6; o.s = lerp(-3.5, 6.5, a / 3.7); o.y = 107 + Math.sin(a * 2) * 0.4; o.l = 43; o.h = FW(Math.PI / 2 - 0.2); o.rz = Math.PI + 0.25 + a * 0.12; o.rx = 0.5; o.pose = 'float'; o.fk = t % 1.3 < 0.12 ? 'blink' : 'blank'; return o; }
  if (hold(t) && t < 78) { const [a, b] = sway(t); o.s = BS - 5.2 + a * 0.4; o.l = 4.5; o.y = 17 + b + RISE(t); o.pose = t > T_POP ? 'panic' : 'float'; o.fk = t > T_POP ? 'scared' : 'blank'; o.str = 1; o.rz = Math.PI + Math.sin(t) * 0.2; return o; }
  if (t >= 84.4 && t < 90.5) { fallIntoPond(o, [8.5, 6], 86.1, t, 4); return o; } if (t > 90.5) { o.s = 12; o.l = 26; o.fk = 'blank'; return o; } o.vis = false; return o; }
const bedAt = t => t >= 43.4 && t < 46.6 ? { s: 0, y: 56 + Math.sin(t * 1.3) * 0.5, l: 0, rx: 0.5 + Math.sin(t * 0.8) * 0.06, ry: 0.55, rz: Math.sin(t * 1.1) * 0.12 } : t >= 83.55 && t < 84.4 ? { s: -1 + (t - 83.55) * 2, y: HANG + 8, l: 4, rx: 0.4, ry: 0.5, rz: Math.sin(t * 9) * 0.15 } : t >= 84.4 && t < 90.5 ? (() => { const x = 86.25 - t; return { s: 8.5, y: x > 0 ? 1 + x * 58 : 0.9 + 1.0 * Math.sin(-x * 5) * Math.exp(x * 1.6), l: 0.5, rx: x > 0 ? 0.2 : 0.06 * Math.sin(t * 2), ry: 0.5, rz: x > 0 ? 0.1 : 0.08 * Math.sin(t * 2.4) }; })() : null;
function sleeper(t) { const o = base(); const b = bedAt(t); if (!b || t < 43.4) { o.vis = false; return o; } o.bed = b; o.fk = 'sleep'; o.s = b.s; o.l = b.l; o.y = b.y; o.zz = 1; return o; }
function chaser(t) { const o = base(); if (t < 25.05) { o.s = -14; o.l = 24; o.h = FW(0.6); o.fk = 'calm'; const a = t - 22.9; if (a > 0) { o.y = a * 3; o.fk = 'scared'; o.pose = 'panic'; } return o; } if (t >= 34.6 && t < 37) { const f = fishAt(0, t); o.s = f.p[0] - 12.2; o.y = f.p[1] - 3.2 + Math.sin(t * 5) * 0.3; o.l = f.p[2] + 0.4; o.h = FW(0.75); o.rx = 0.7; o.pose = 'reach'; o.kick = 1; o.fk = 'star'; return o; } if (t > 90.5) { o.s = -22; o.l = 26; o.fk = 'calm'; return o; } o.vis = false; return o; }
function state(i, t) { return i === BOBI ? bob(t) : i === TIMI ? tim(t) : i === MIKEI ? mike(t) : i === STEVEI ? steve(t) : i === SLEEP ? sleeper(t) : i === CHASE ? chaser(t) : crowd(i, t); }
function fishAt(j, t) {
  if (t >= T_POND && t < 34.6) { const b = blobAt(t), a = t * (1.1 + HR[j] * 0.8) + j * 2.1, r = 0.55 + 0.25 * HR[j + 20]; return { p: [b.s + Math.cos(a) * b.rx * r, b.y + (HR[j + 40] - 0.5) * b.ry * 1.1, b.l + Math.sin(a) * b.rx * r * 0.8 - (j ? 0 : 3)], yaw: -a - Math.PI / 2, roll: 0, k: t < T_POND + 0.8 ? 0 : j ? 0.8 : 0 }; }
  if (t >= 34.6 && t < 37) { const x = t - 34.6; if (!j) return { p: [-6 + x * 10, 50 + Math.sin(x * 4) * 0.6, 16], yaw: -0.25, roll: Math.sin(x * 4) * 0.12, k: 1 }; const d = 6 + HR[j + 60] * 18; return { p: [-16 + x * 19 - j * 2.3 + 10 * (j % 2), 50 + (j % 2 ? 1 : -1) * (5.5 + HR[j + 80] * 7) + Math.sin(x * 5 + j) * 1.2, 16 - d], yaw: -0.2, roll: Math.cos(x * 5 + j) * 0.3, k: 1.15 }; }
  if (t >= 46.6 && t < 50.3 && j === 3) { const s = steve(t); return { p: [s.s + 0.6, s.y + 6.4, s.l + 1], yaw: -0.3 + Math.sin(t * 2) * 0.3, roll: 0.1, k: 1 }; }
  return null;
}
const heroFish = t => { if (t < T_FISH || t > 95.6) return null; const e = lineEnd(Math.min(t, 94.3)); const a = Math.max(0, t - 94.35); const yw = t < 93.2 ? -Math.PI / 2 + 0.4 + Math.sin(t * 7) * 0.4 : lerp(-1.9, -2.6, ss(93.2, 93.9, t)), rl = t < 93.2 ? 1.35 : lerp(1.1, 0.15, ss(93.3, 93.8, t)), L = 1.9; return { p: [e[0] - L * Math.cos(yw) * Math.cos(rl) - 9 * Math.max(0, a - 0.45) ** 2, e[1] - L * Math.sin(rl) + Math.max(0, a * 3 + a * a * 11), e[2] + L * Math.sin(yw) * Math.cos(rl) + a * 0.8], yaw: yw, roll: rl, flap: t > 93.6 ? 1 : 0.25, a }; };
function sheepAt(j, t) {
  const SHP = [[4.2, 25], [-24, 33], [24, 31], [-34, 24], [36, 24], [-30, 48], [18, 46], [-8, 52], [33, 50], [-19, 44], [9, 60], [-40, 54]]; const [s, l] = SHP[j]; const o = { s, l, y: 0, h: j ? HR[j + 5] * 6 : 2.35, rx: 0, rz: 0, vis: true };
  if (t < 25.1 || t >= 90.5) { const a = t < 25.1 ? t - (j ? T_LIFT + 0.2 + HR[j + 30] * 0.8 : 21.1) : 0; if (a > 0) { o.y = a * (j ? 2.5 : 2.6) * ss(0, 0.7, a); o.rz = a * 0.12; o.rx = -a * 0.1; o.leg = 1; } else o.chew = 1; return o; }
  if (t < 43.4) { const a = t - T_LIFT; o.y = a * 2.2; o.rx = a * 0.11 + j; o.rz = a * 0.07; o.leg = 1; if (!j) { if (t >= 37 && t < 39.9) { o.s = 7; o.y = 52; o.l = 8; } else if (t >= 39.9) o.vis = false; } return o; }
  if (t < 46.6) { const u = ((t - 43.4) * 0.62 + j * 0.5) - 0.35; if (j > 5 || u < 0 || u > 1) { o.vis = false; return o; } const uu = u; o.s = lerp(-15, 15, uu); o.y = 58.5 + 9.5 * Math.sin(uu * Math.PI); o.l = -1.5; o.h = 0.25; o.rx = -0.5 * Math.cos(uu * Math.PI); o.leg = 1; return o; }
  if (t < 62.85) { const a = t - T_LIFT; o.y = Math.min(a * 2.2, 80) - j; o.rx = a * 0.11 + j; o.leg = 1; return o; }
  if (t < T_HOLD) { if (j) { o.vis = false; return o; } if (t < 63.8) { [o.s, o.y, o.l] = yank(t, 62.95, CT); o.h = 1.2; o.rz = Math.sin(t * 13) * 0.25; o.leg = 1; return o; } o.s = -17.5; o.l = -1; o.y = 12.5 + Math.sin(t * 2.2) * 0.4; o.h = 1.2; o.rz = Math.sin(t * 1.4) * 0.2; o.tie = [-19, 1.6, 2.6]; o.leg = 1; return o; }
  if (t < 78) { const [a, b] = sway(t); const q = j ? [[-10, 24, 6], [9, 22, 7], [-17, 34, 8], [15, 33, 8], [-2, 23, 9], [4, 30, 13], [-9, 38, 13], [9, 44, 13], [-16, 48, 8], [0, 52, 13], [17, 46, 6]][j - 1] : [0.5, 20, 8]; o.s = BS + q[0] + a; o.y = q[1] + b + RISE(t); o.l = q[2]; o.h = 1.3 + Math.sin(j) * 0.5; o.rz = Math.sin(t * 1.5 + j) * 0.15; o.leg = 1; o.str = 1; return o; }
  if (t < 84.4) { if (j) { o.vis = false; return o; } const f = t > T_FALL ? 72 * (t - T_FALL) ** 2 : 0; o.s = 5.6; o.l = ROW; o.y = HANG + 0.4 - f + Math.sin(t * 2 + 2) * 0.2; o.h = Math.PI / 2 + 0.15; o.leg = 1; if (t >= 83.55) { o.s = 0.5; o.y = HANG - 12; o.rx = t * 5; } return o; }
  if (t < 86.8) { if (j > 1) { o.vis = false; return o; } const ts = j ? 86.4 : 85.8, w = j ? [-1, -5] : [4, 3]; const x = ts - t; o.s = w[0]; o.l = w[1]; o.h = 1.4; o.leg = 1; o.y = x > 0 ? 1 + x * 58 : -1.6 - 1.5 * Math.sin(clamp(-x / 0.5, 0, 1) * Math.PI); o.rx = x > 0 ? x * 6 : 0; o.ts = ts; if (x > 1.1) o.vis = false; return o; }
  o.chew = 1; return o;
}
// boots: [pos, rotY, rotX, visible]
function bootsAt(t) {
  const on = t >= 13.2 && t < T_POP, B = bob(t), r = []; const f = B.h; const loc = (x, y, z) => { const v = V3(x, y, z).applyEuler(new THREE.Euler(B.rx || 0, Math.PI / 2 - f - YAW, 0, 'YXZ')); return [B.s + v.x, B.y + v.y, B.l + v.z]; }; const yaw = Math.PI / 2 - f - YAW;
  for (const i of [0, 1]) { const s = i ? 1 : -1; let q = null;
    if (t < 8.1) q = { v: 0 }; else if (t < 10) { if (i) q = { v: 0 }; else { const e = lineEnd(t); q = { p: [e[0], e[1] - 2.7, e[2]], ry: 1.1 + Math.sin(t * 3) * 0.4, rx: 0.25, v: t > 8.85 }; } }
    else if (t < 13.2) { if (!i) q = { p: [BS + 0.3, DY, 1.9 + 0.3], ry: 1.0, rx: 0, v: 1 }; else { const e = lineEnd(t); q = { p: [e[0], e[1] - 2.7, e[2]], ry: 1.1 + Math.sin(t * 3) * 0.4, rx: 0.25, v: 1 }; } }
    else if (t < 15.9) { const ts = i ? 14.4 : 13.75; const k = ss(ts - 0.22, ts, t); const p = loc(s * 0.95, 0, 0.1); q = { p: [p[0], Math.max(DY, p[1]) + (1 - k) * 4.2, p[2]], ry: yaw, rx: 0, v: t > ts - 0.35 }; }
    else if (t < T_POP) { if (B.sit) { const p = loc(s * 0.9, 0.15, 1.5); q = { p, ry: yaw + s * 0.12, rx: -0.75, v: 1 }; } else { const p = [B.s + Math.cos(f2(f)) * 0, DY, B.l]; const v = V3(s * 0.95, 0, 0.1).applyEuler(new THREE.Euler(0, yaw, 0)); const creak = t > 72.4 ? Math.sin(t * 34 + i) * 0.05 * ss(72.6, 74.8, t) : 0; q = { p: [BS + v.x, DY, v.z], ry: yaw + creak * 2, rx: creak, v: 1 }; } }
    else if (t < 90.5) { const v = V3(s * 0.95, 0, 0.1).applyEuler(new THREE.Euler(0, YB, 0)); const a = t - T_POP; q = { p: [BS + v.x, DY + 0.5 * Math.max(0, Math.sin(a * 12)) * Math.exp(-a * 5), v.z], ry: YB, rx: 0, v: 1 }; }
    else q = { p: [-11.4 + i * 1.8, DY, -1.9], ry: 0.3 + i * 0.15, rx: 0, v: 1 };
    r.push(q); }
  let q = { v: 0 }; if (t >= 63.8 && t < T_TOSS) { const e = lineEnd(t); q = { p: [e[0], e[1] - 2.7, e[2]], ry: 1.1 + Math.sin(t * 3) * 0.4, rx: 0.25, v: 1 }; } else if (t >= T_TOSS && t < 66.4) { const a = t - T_TOSS; const p0 = ROD(T_TOSS)[2]; q = { p: [p0[0] - a * 9, p0[1] - 5 + a * 34, p0[2] + a * 3], ry: 1 + a * 3, rx: a * 8, v: 1 }; }
  else if (t > 95.6) { const top = DY + 4.95; const x = T_BONK - t; if (x > 0) q = { p: [BS + 0.2, top + x * 46, 0.1], ry: 1, rx: x * 9 + Math.PI, v: 1 }; else { const b = Math.max(0, Math.sin(-x * 8)) * 2.2 * Math.exp(x * 3); q = { p: [BS + 0.1, top - 0.2 + b, 0.15], ry: 1 + x * 0.6 * Math.exp(x * 2), rx: 0.12 * Math.sin(-x * 10) * Math.exp(x * 3), rz: 0.2, v: 1 }; } }
  r.push(q); return r;
}
const f2 = x => x; const YB = Math.PI / 2 - FW(Math.PI / 2 - 0.1) - YAW;

// ---------- text helpers ----------
function txt(s, x, y, size, col, a = 1, lw = null) { octx.save(); octx.globalAlpha = a; octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = lw ?? size * 0.17; octx.strokeStyle = '#22161e'; octx.strokeText(s, x, y); octx.fillStyle = col; octx.fillText(s, x, y); octx.restore(); }
function shadowTxt(s, x, y, size, col) { octx.save(); octx.globalAlpha = 0.35; octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = size * 0.17; octx.strokeStyle = '#000'; octx.strokeText(s, x + 4, y + 8); octx.restore(); txt(s, x, y, size, col); }

// ---------- shots ----------
let FOCUS = V3(0, 0, 0), shakeAmt = 0;
const cam = (pos, look, fov = 38) => { if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); } camera.position.copy(pos); camera.lookAt(look); FOCUS.copy(look); };
const SHOTS = [1.9, 3.5, 4.3, 5.4, 8.1, 10.0, 11.6, 13.2, 15.9, 18.2, 20.1, 22.6, 25.0, 27.5, 29.6, 32.0, 34.6, 37.0, 39.9, 41.6, 43.4, 46.6, 50.3, 52.0, 54.4, 57.2, 60.4, 62.0, 62.85, 63.8, 66.4, 68.6, 72.4, 74.6, 76.6, 78.0, 81.0, 83.55, 84.4, 86.8, 90.5, 93.2, 95.6];
const shotN = t => { const i = SHOTS.findIndex(x => t < x); return i < 0 ? SHOTS.length : i; };
function shot(t, st) {
  const n = shotN(t), a = n ? SHOTS[n - 1] : 0, b = SHOTS[n] ?? TOTAL, k = (t - a) / (b - a);
  switch (n) {
    case 0: return cam(SL(BS + lerp(6, 3, k), lerp(92, 100, k), 8), SL(BS, 0, lerp(27, 29, k)), 46);
    case 1: return cam(SL(lerp(4, 2, k), lerp(66, 62, k), 9), SL(0, 8, 9), 48);
    case 3: return cam(SL(lerp(-50, -40, k), lerp(170, 140, k), lerp(150, 120, k)), SL(0, 4, 0));
    case 4: return cam(SL(lerp(-5, -6, k), lerp(40, 37, k), 10), SL(-8.4, 0, 5.2));
    case 5: return cam(SL(lerp(-2, -2.5, k), lerp(35, 32, k), 7), SL(-5, 0.6, 5));
    case 6: return cam(SL(1.5, lerp(25, 22, k), 8), SL(-5.6, 0.8, 5));
    case 7: return cam(SL(-9, lerp(31, 28, k), 8.5), SL(-11, 0.6, 5));
    case 8: return cam(SL(lerp(-3.5, -4.5, k), lerp(28, 25, k), 6), SL(BS, 0.4, 4.4));
    case 9: return cam(SL(lerp(8, 4, k), lerp(80, 72, k), 603), SL(0, 0, 604), 42);
    case 10: return cam(SL(8, lerp(43, 38, k), 607), SL(0.6, 2, 604.5), 42);
    case 11: return cam(SL(lerp(2, 1, k), lerp(60, 57, k), 9), SL(0.8, 24, lerp(4.4, 5.6, k)));
    case 12: return cam(SL(lerp(-10, -4, k), lerp(96, 90, k), lerp(26, 22, k)), SL(0, 0, lerp(5, 15, k)), 46);
    case 13: return cam(SL(27, lerp(42, 38, k), 14), SL(28, 5, 9.6));
    case 14: { const h = houseAt(MH, t); return cam(SL(22, 62, 11), SL(28, 5, 7 + h.y * 0.85), 42); }
    case 15: { const q = blobAt(Math.max(t, T_POND)); return cam(SL(lerp(10, 6, k), 66, 15), SL(0, 0, lerp(4, 12, ss(0.1, 1, k))), 40); }
    case 16: { const q = blobAt(t); return cam(SL(5, lerp(44, 38, k), q.y + 4), SL(4, 0, q.y), 38); }
    case 17: return cam(SL(lerp(0, 9, k), 56, 53), SL(lerp(0, 9, k), 12, 48.5), 48);
    case 18: return cam(SL(3, lerp(52, 46, k), 49), SL(0.2, 22, 49.2));
    case 19: return cam(SL(0, 72, 48), SL(lerp(1, -3, k), 18, 49), 46);
    case 20: return cam(SL(lerp(4, 2, k), lerp(37, 34, k), 62), SL(0, 4, 62.5), 42);
    case 21: return cam(SL(lerp(13, 10, k), lerp(34, 31, k), 72), SL(0, 0, 60), 44);
    case 22: return cam(SL(lerp(6, 2, k), 62, 136), SL(0, 12, 70), 48);
    case 23: return cam(SL(lerp(10, 6, k), lerp(96, 88, k), 50), SL(-3, 0, 4), 40);
    case 24: return cam(SL(-1, lerp(40, 34, k), 9), SL(-5.6, 0.6, 4.6));
    case 25: return cam(SL(lerp(3, 2, k), lerp(17, 15, k), 4.4), SL(BS + 1.4, 0.6, 2.6));
    case 26: return cam(SL(lerp(-3, -4, k), lerp(27, 22, k), 10), SL(BS + 0.6, 0, 6));
    case 27: return cam(SL(-1, 24, 2.6), SL(-5.4, 0, lerp(10, 15, ss(0.3, 0.7, k))), 58);
    case 28: return cam(SL(-1.5, 46, 8), SL(-2.6, 0, 8.6), 40);
    case 29: return cam(SL(3, 45, 11), SL(-3, 0, 8.8), 42);
    case 30: return cam(SL(1, lerp(34, 31, k), 9), SL(-4.8, 0.4, 7.2), 40);
    case 31: return cam(SL(lerp(2, 0, k), 66, 10), SL(0, 0, 13.5), 46);
    case 32: { const e = ss(0, 0.32, k); return cam(SL(BS + 3, lerp(34, 124, e) + 6 * k, lerp(7, 24, e)), SL(BS, 0, lerp(7, 34, e)), 40); }
    case 33: return cam(SL(BS + lerp(3, 2, k), lerp(25, 21, k), 4), SL(BS, 0, lerp(5.2, 4.2, k)));
    case 34: return cam(SL(BS + 2.5, 21, 4.4), SL(BS, 0, Math.min(8, 4.2 + RISE(t) * 0.8)), 42);
    case 35: return cam(SL(BS + 2, 17, 2.4), SL(BS, 0, lerp(14, 22, k)), 70);
    case 36: return cam(SL(-7, lerp(72, 66, k), 607), SL(0, 0, 606.5), 44);
    case 37: return cam(SL(lerp(2, 1, k), ROW + lerp(50, 44, k), HANG + 4), SL(0, ROW, HANG + 3.2), 38);
    case 38: return cam(SL(0, ROW + 36, HANG + 2), SL(0, ROW, HANG), 46);
    case 39: return cam(SL(lerp(4, 2, k), lerp(64, 58, k), 30), SL(0, 0, 5), 44);
    case 40: return cam(SL(lerp(19, 22, k), lerp(66, 60, k), 19), SL(24.5, 6, 9), 42);
    case 41: return cam(SL(lerp(-4, -4.6, k), lerp(42, 39, k), 10), SL(-7, 0, 5.3), 40);
    case 42: { const f = heroFish(t) || { a: 1 }; return cam(SL(2.6, 21, 6), SL(-0.2, 1.2, 4.2 + Math.min(8, Math.max(0, f.a * 3 + f.a * f.a * 8)) * 0.35), 38); }
    default: return cam(SL(lerp(-5.5, -6, k), lerp(35, 32, k), 9.5), SL(-9.8, 0.2, 6), 38);
  }
}
// ---------- overlay ----------
const W_ = '#ffffff', Y_ = '#ffd84a', O_ = '#ff9a4a', R_ = '#ff5a3a', B_ = '#7fc8ff', G_ = '#8ff05a', K_ = '#ff9ab8';
const CAP = [
  [0.15, 1.8, [['WHAT HAPPENS IF I', W_, 84], ['TURN OFF', Y_, 124]]], [1.95, 3.4, [['GRAVITY', Y_, 134], ['in a tiny village?', W_, 84]]],
  [4.95, 6.2, [['So this is', W_, 80], ['BOB.', Y_, 120]]], [6.2, 8.0, [["He's been fishing", W_, 80], ['since SUNRISE', O_, 108]]], [8.25, 9.95, [["So far he's caught", W_, 80], ['a BOOT.', Y_, 120]]],
  [10.2, 11.5, [['And then...', W_, 80], ['the OTHER boot.', Y_, 104]]], [11.7, 13.1, [['Tim thinks', B_, 84], ["that's HILARIOUS", W_, 96]]], [13.3, 14.4, [['But hey,', W_, 80], ['FREE BOOTS', Y_, 120]]], [14.45, 15.8, [['Bob put them', W_, 84], ['ON.', Y_, 124]]],
  [16.1, 18.1, [["Okay, so I've got", W_, 80], ['this SWITCH up here', Y_, 92]]], [18.4, 20.0, [['And look...', W_, 80], ['I had to KNOW.', O_, 108]]],
  [20.5, 22.4, [['At first it was just', W_, 76], ['ONE SHEEP', W_, 122]]], [22.75, 24.8, [['Then it was', W_, 84], ['EVERYBODY', Y_, 128]]],
  [25.25, 26.5, [['Mike grabbed onto', K_, 84], ['his HOUSE', W_, 112]]], [26.5, 27.45, [['Smart.', W_, 116]]], [27.7, 29.4, [['The house was', W_, 80], ['LEAVING TOO.', O_, 112]]],
  [29.95, 31.9, [['Even the POND', B_, 104], ['got up and left', W_, 88]]], [32.2, 33.2, [["Steve's in there.", G_, 96]]], [33.2, 34.5, [['Steve', G_, 90], ["can't SWIM.", W_, 116]]],
  [34.8, 36.8, [['The fish, though?', W_, 80], ['LOVED it.', O_, 120]]], [37.2, 38.5, [['Then Tim found out', B_, 80], ['what happens', W_, 92]]], [38.5, 39.85, [['when you', W_, 84], ['SNEEZE', Y_, 128]]],
  [T_ACHOO, 41.5, [['ACHOO!!', G_, 170]]], [41.9, 43.2, [['Yeah.', W_, 90], ['THAT.', Y_, 124]]], [43.7, 46.2, [['This guy slept through', W_, 74], ['THE WHOLE THING', '#d0a8ff', 100]]],
  [46.95, 48.4, [['Only problem is...', W_, 92]]], [48.4, 50.2, [['nobody was coming', W_, 80], ['BACK DOWN.', R_, 120]]], [50.55, 51.9, [['Well...', W_, 80], ['except BOB.', Y_, 120]]],
  [52.2, 54.2, [["Bob hadn't even", W_, 80], ['NOTICED.', Y_, 120]]], [54.65, 57.1, [['Those boots weigh more', W_, 72], ['than a HOUSE', O_, 112]]],
  [57.4, 58.9, [['So he did the one thing', W_, 72], ["he'd been PRACTICING", Y_, 86]]], [58.9, 60.3, [['all', W_, 80], ['DAY.', Y_, 124]]], [60.7, 61.95, [['He went', W_, 84], ['FISHING!', Y_, 130]]],
  [62.1, 62.85, [['He got TIM.', B_, 112]]], [62.9, 63.75, [['He got a SHEEP.', W_, 104]]], [64.0, 65.2, [['He got', W_, 80], ['another BOOT.', Y_, 112]]], [65.2, 66.3, [["Don't ask me.", W_, 100]]],
  [66.6, 68.5, [['He even got', W_, 80], ["MIKE'S HOUSE!", K_, 110]]], [69.0, 71.3, [["And now Bob's holding", W_, 76], ['the ENTIRE TOWN', Y_, 104]]],
  [72.6, 73.5, [['And you know what?', W_, 86]]], [73.5, 74.75, [['The boots', W_, 84], ['HELD.', G_, 128]]], [75.2, 76.55, [["Bob's feet", Y_, 92], ['did NOT.', R_, 120]]],
  [78.2, 79.6, [['Okay, okay,', W_, 92], ['my bad.', W_, 96]]], [79.6, 80.95, [['I turned it', W_, 80], ['back ON.', G_, 120]]], [81.35, 82.9, [["I probably should've", W_, 76], ['WARNED them.', O_, 108]]],
  [84.5, 86.4, [['Luckily, the POND', B_, 88], ['landed FIRST', W_, 104]]], [87.1, 88.7, [["Mike's house is", K_, 84], ['UPSIDE DOWN now', W_, 96]]], [88.7, 90.4, [["He says it's", W_, 80], ['ROOMIER.', K_, 120]]],
  [90.85, 91.6, [['And BOB?', Y_, 118]]], [91.6, 93.1, [['He finally caught', W_, 80], ['a FISH!', O_, 124]]], [93.45, 95.4, [['But that fish', W_, 80], ['KNOWS THINGS now.', O_, 94]]],
  [97.0, 98.9, [["Oh. And there's", W_, 80], ['that OTHER BOOT.', Y_, 100]]],
];
function nameTag(name, i, st, t, t0, col = '#ffd84a', hh = 7.4) {
  const q = state(i, st); const p = SL(q.s, q.l, q.y + hh).project(camera); if (p.z > 1) return; const x = (p.x + 1) / 2 * SW, y = (1 - p.y) / 2 * SH;
  octx.save(); octx.translate(x, y - 30); const sc = backOut((t - t0) / 0.25) * 0.85; octx.scale(sc, sc); octx.fillStyle = col; octx.strokeStyle = '#22161e'; octx.lineWidth = 6; const w = name.length > 4 ? 115 : 95; octx.beginPath(); octx.roundRect(-w, -34, 2 * w, 68, 34); octx.fill(); octx.stroke();
  octx.beginPath(); octx.moveTo(-14, 32); octx.lineTo(0, 54); octx.lineTo(14, 32); octx.fill(); octx.stroke(); octx.fillRect(-16, 26, 32, 9); txt(name, 0, 2, 48, '#2a1e1e', 1, 0.1); octx.restore();
}
function drawOverlay(t) {
  const st = simTime(t);
  if (t >= COLD && t < CARD) { octx.fillStyle = '#000'; octx.fillRect(0, 0, SW, SH); const k = backOut((t - COLD) / 0.2); octx.save(); octx.translate(SW / 2, SH / 2); octx.scale(k, k); txt('3 HOURS EARLIER...', 0, 0, 84, '#ffffff', 1, 10); octx.restore(); return; }
  const g = octx.createRadialGradient(SW / 2, SH / 2, SH * 0.35, SW / 2, SH / 2, SH * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.24)'); octx.fillStyle = g; octx.fillRect(0, 0, SW, SH);
  if (t > 5.5 && t < 8.1) { nameTag('BOB', BOBI, st, t, 5.5, '#ffd84a', 6.8); if (t > 6.0) nameTag('TIM', TIMI, st, t, 6.0, '#7fc8ff'); }
  if (t > 25.3 && t < 27.5) nameTag('MIKE', MIKEI, st, t, 25.3, '#ff9ab8', 6.2); if (t > 32.3 && t < 34.6) nameTag('STEVE', STEVEI, st, t, 32.3, '#8ff0a0', 7);
  for (const [t0, t1, lines] of CAP) { if (t < t0 || t >= t1) continue; lines.forEach(([s, col, size], j) => { const k = (t - t0 - j * 0.12) / 0.25; if (k <= 0) return; const o = t > t1 - 0.12 ? Math.max(0, (t1 - t) / 0.12) : 1; octx.save(); octx.translate(SW / 2, [320, 400][j]); const sc = backOut(k) * o; octx.scale(sc, sc); shadowTxt(s, 0, 0, Math.round(size * 0.76), col); octx.restore(); }); }
  const fl = t > 3.3 && t < COLD ? (t - 3.3) / 0.2 : t >= T_OFF && t < T_OFF + 0.2 ? 0.5 * (1 - (t - T_OFF) / 0.2) : t >= T_ON && t < T_ON + 0.2 ? 0.5 * (1 - (t - T_ON) / 0.2) : 0; if (fl > 0) { octx.fillStyle = `rgba(255,250,240,${fl})`; octx.fillRect(0, 0, SW, SH); }
  if (t > TOTAL - 0.2) { octx.fillStyle = `rgba(0,0,0,${(t - TOTAL + 0.2) / 0.2})`; octx.fillRect(0, 0, SW, SH); }
}

// ---------- update ----------
let HV = null; const _o = new THREE.Object3D(), PIV = V3(0, 2.4, 0);
function update(t, vt) {
  shakeAmt = 0; const quake = (t0, amp, dur) => { const a = t - t0; if (a >= 0 && a < dur) shakeAmt = Math.max(shakeAmt, amp * (1 - a / dur)); };
  quake(13.75, 0.12, 0.2); quake(14.4, 0.12, 0.2); quake(15.25, 0.3, 0.35); quake(T_OFF, 0.6, 0.4); quake(T_MH, 0.35, 0.8); quake(T_ACHOO, 0.9, 0.4); quake(T_SPLAT, 0.8, 0.35); quake(T_POP, 0.35, 0.3); quake(T_ON, 0.6, 0.4); quake(T_PLAND, 1.3, 0.8); quake(T_HLAND, 1.2, 0.7); quake(T_BONK, 0.3, 0.3); if (t > 66.5 && t < T_HOLD) shakeAmt = 0.08; if (t >= 83.55 && t < 84.4) shakeAmt = 0.25;
  uT.value = t; const n = shotN(vt); const fl = ss(T_OFF, T_OFF + 4, t) * (1 - ss(T_ON, T_ON + 0.4, t)); const high = n === 22 ? 1 : 0;
  scene.background.copy(C('#8fd3ff')).lerp(C('#b9b4ff'), fl * 0.55); if (high) scene.background.copy(C('#7f8ff0')); if (n === 9 || n === 10 || n === 36) scene.background.copy(C('#7cc4ff')); scene.fog.color.copy(scene.background);
  sun.intensity = 2.4; hemi.intensity = 1.6;
  // pond / mud
  const wet = t < T_POND || t >= T_PLAND; PONDM.forEach(m => m.visible = wet); mud.visible = !wet; const B_l = blobAt(t); blob.visible = !!B_l; if (B_l) { blob.position.set(B_l.s, B_l.y, B_l.l); blob.scale.set(B_l.rx, B_l.ry, B_l.rx); }
  // houses
  houses.forEach((h, k) => { const q = houseAt(k, t); h.vis = q.vis; h.outer.visible = q.vis; h.outer.rotation.order = 'YXZ'; h.outer.position.copy(SL(q.s, q.l, q.y)); if (h.ry0 === undefined) h.ry0 = h.outer.rotation.y; h.outer.rotation.set(q.rx, q.ry === null ? h.ry0 : YAW + q.ry, q.rz); h.outer.scale.set(1 / Math.sqrt(q.sq), q.sq, 1 / Math.sqrt(q.sq)); h.q = q; patch[k].visible = q.y > 0.05 || !q.vis; if (t >= 84.4 && k === MH) patch[k].visible = true; h.boards.visible = h.eyes.visible = false; h.smoke.forEach((sm, j) => { const ph = (t * 0.45 + j / 3 + k * 0.17) % 1; sm.visible = k % 2 === 0 && !(k === MH && t > 84); sm.position.set(h.chimney.x + Math.sin(ph * 6 + k) * 0.6, h.chimney.y + 1.8 + ph * 5, h.chimney.z); sm.scale.setScalar(0.6 + ph * 1.2); sm.material.opacity = 0.6 * (1 - ph); }); });
  // boots, rod, line
  bootsAt(t).forEach((q, i) => { const b = BOOT[i]; b.visible = !!q.v; if (!q.v) return; b.position.set(...q.p); b.rotation.order = 'YXZ'; b.rotation.set(q.rx || 0, q.ry, q.rz || 0); });
  const rodOn = !(t >= T_HOLD && t < 90.5) && !(t >= 11.6 && t < 13.2 && false); rod1.visible = rod2.visible = fline.visible = rodOn && !(t > 13.2 && t < 15.9); hookM.visible = false; bobber.visible = false; if (rod1.visible) { const r = ROD(t), e = lineEnd(t); link(rod1, r[0], r[1]); link(rod2, r[1], r[2]); link(fline, r[2], e); const wat = e[1] < 1.3 && e[1] > 0; bobber.visible = wat; bobber.position.set(...e); if (!wat && ((t > 57.2 && t < 62) || t > T_TOSS && t < 66.4 || t > 94.35)) { hookM.visible = true; hookM.position.set(e[0], e[1] - 0.3, e[2]); } }
  // switch + hand
  const swOn = n === 9 || n === 10 || n === 36; SW_.visible = hand.visible = swOn; swClouds.forEach(c => c.visible = swOn); if (swOn) { const off = t < 50 ? ss(T_OFF - 0.07, T_OFF, t) : 1 - ss(T_ON - 0.07, T_ON, t); lever.rotation.x = lerp(-0.62, 0.62, off); const sc = 0.62; hand.scale.setScalar(sc); if (t < 50) { const inn = ss(16.2, 17.2, t); const hov = t < T_OFF - 0.25 ? Math.sin(t * 5) * 0.5 + (t > 18.2 ? 0.8 * Math.sin(t * 9) * (t < 19.2 ? 1 : 0.2) : 0) : 0; const push = ss(T_OFF - 0.14, T_OFF, t); hand.rotation.set(0, 0, 0.25 - (1 - inn) * 0.3); hand.position.set(3.1 + (1 - inn) * 18, 600 + lerp(7.2, 1.9, push) + hov + (1 - inn) * 32, 6.6); } else { const inn = ss(78.6, 79.6, t); const push = ss(T_ON - 0.14, T_ON, t); hand.rotation.set(0, 0, Math.PI + 0.25); hand.position.set(-3.3 - (1 - inn) * 12, 600 - lerp(8.0, 2.4, push) - (1 - inn) * 40 + Math.sin(t * 6) * 0.3 * (1 - push), 6.6); } }
  // clouds
  const sky = t > T_LIFT && t < 84.4 && !swOn || n === 0; skyC.forEach((c, j) => { c.visible = sky && n !== 38 && n !== 31 && n !== 23; }); cloudX.visible = n === 19 && t < T_ACHOO + 0.2; if (n === 37) skyC.forEach((c, j) => { c.visible = true; }); 
  streaks.forEach((m, j) => { m.visible = n === 38; if (m.visible) { const y = (HR[j + 10] * 60 + t * 130) % 60 - 30; m.position.set((HR[j + 60] - 0.5) * 34, HANG + y, ROW - 10 + HR[j + 100] * 18); } });
  // bed
  const bd = bedAt(t); bed.visible = !!bd; if (bd) { bed.position.set(bd.s, bd.y, bd.l); bed.rotation.order = 'YXZ'; bed.rotation.set(bd.rx, bd.ry, bd.rz); }
  // fish
  const setFish = (F, q, j) => { F.g.visible = !!q && q.k !== 0; if (!F.g.visible) return; F.g.position.set(...q.p); F.g.rotation.order = 'YXZ'; F.g.rotation.set(0, q.yaw, q.roll); F.g.scale.setScalar(F.sc * (q.k ?? 1)); const fp = q.flap ?? 1; F.tl.rotation.y = Math.sin(t * 16 + j) * 0.5; F.fins[0].rotation.x = Math.sin(t * 22 * (0.5 + fp / 2) + j) * 0.9 * fp; F.fins[1].rotation.x = -F.fins[0].rotation.x; };
  FISH.forEach((F, j) => setFish(F, fishAt(j, t), j)); setFish(HF, heroFish(t), 0);
  strN = 0; const f0 = t >= 34.6 && t < 37 ? fishAt(0, t) : null; frod.visible = bait.visible = !!f0; if (f0) { const p = f0.p, a = [p[0] - 0.4, p[1] + 1.4, p[2] + 0.6], b = [p[0] - 6.5, p[1] + 4.6, p[2] + 0.8]; link(frod, a, b); const c = [b[0] + Math.sin(t * 6) * 0.4, p[1] + 0.6, b[2]]; str(b, c, 0.8); bait.position.set(c[0], c[1] - 0.6, c[2]); bait.rotation.set(0.3, t * 1.5, 0.1); }
  // sheep
  SHEEP.forEach((S, j) => { const q = sheepAt(j, t); S.q = q; S.g.visible = q.vis; if (!q.vis) return; S.g.rotation.order = 'YXZ'; S.g.rotation.set(q.rx || 0, Math.PI / 2 - q.h, q.rz || 0); const c = V3(0, 2.2, 0); S.g.position.set(q.s, q.y + 2.2, q.l).sub(c.applyEuler(S.g.rotation)); S.hd.rotation.x = q.chew ? 0.35 + Math.sin(t * 9 + j) * 0.08 : Math.sin(t * 2 + j) * 0.12; S.lg.forEach((p, i) => p.rotation.x = q.leg ? Math.sin(t * 9 + i * 1.7 + j) * 0.6 : 0); if (q.tie) str(q.tie, [q.s, q.y + 1, q.l], 1.4); });
  // particles
  let ci = 0, di = 0; BURSTS.forEach(([t0, p0, n_, v, up, size, cols, life, wat], bi) => { const a = t - t0; if (a < 0 || a > life) return; const p = SL(p0[0], p0[2], p0[1]); for (let j = 0; j < n_; j++) { if ((wat ? di : ci) >= CRN) break; const h1 = HR[(j * 3 + bi * 97) % 3999], h2 = HR[(j * 3 + 1 + bi * 97) % 3999], an = HR[(j * 3 + 2 + bi * 97) % 3999] * 6.283; const r = v * (0.1 + 1.2 * h1) * a, y = p.y + up * (0.2 + 1.1 * h2) * a - 17 * a * a; _o.position.set(p.x + Math.cos(an) * r, Math.max(0.2, y), p.z + Math.sin(an) * r); _o.rotation.set(a * 8 + j, a * 6, 0); _o.scale.setScalar(size * (0.6 + h2 * 0.8) * (a > life - 0.25 ? (life - a) / 0.25 : 1) * (wat && y < 0.2 ? 0.01 : 1)); _o.updateMatrix(); const M = wat ? dropI : crumbI, q = wat ? di++ : ci++; M.setMatrixAt(q, _o.matrix); M.setColorAt(q, cols[j % cols.length]); } });
  const drop = (s, y, l, r, c) => { if (di >= CRN || r <= 0) return; _o.position.copy(SL(s, l, y)); _o.rotation.set(0, 0, 0); _o.scale.setScalar(r); _o.updateMatrix(); dropI.setMatrixAt(di, _o.matrix); dropI.setColorAt(di++, c); };
  const pebble = (s, y, l, r, c, w) => { if (ci >= CRN) return; _o.position.copy(SL(s, l, y)); _o.rotation.set(w, w * 1.3, 0); _o.scale.setScalar(r); _o.updateMatrix(); crumbI.setMatrixAt(ci, _o.matrix); crumbI.setColorAt(ci++, c); };
  let pi = 0; const puff = (s, y, l, r, o, col = '#e8d4b0') => { if (pi >= puffs.length || r <= 0) return; const m = puffs[pi++]; m.visible = true; m.position.copy(SL(s, l, y)); m.scale.setScalar(r); m.material.opacity = o; m.material.color.set(col); };
  PUFFS.forEach(([t0, p, n_, r, s, col]) => { const a = t - t0; if (a < 0 || a > 1.2) return; for (let j = 0; j < n_; j++) { const an = j / n_ * 6.283 + 0.3, d = r * (0.4 + (1 - Math.exp(-a * 3.2)) * (0.8 + (j % 3) * 0.2)); puff(p[0] + Math.cos(an) * d, p[1] + 0.8 + a * (1.5 + j % 3) * 1.5, p[2] + Math.sin(an) * d, s * (0.5 + a * 0.6) * (1 - ss(0.7, 1.2, a)), 0.9 * (1 - a / 1.2), col); } });
  if (t > 21 && t < 75 && !hold(t) && !swOn && n < 32) for (let j = 0; j < 70; j++) { const ph = (t * 0.16 + HR[j + 900]) % 1, a = HR[j + 1000] * 6.283, r = j < 26 ? 1.5 + HR[j + 1100] * 5 : 8 + HR[j + 1100] * 40; const c = j < 26 ? [BS + 1, 1] : [0, 4]; pebble(c[0] + Math.cos(a) * r, (j < 26 ? 1.6 : 0.2) + ph * (j < 26 ? 9 : 14) * ss(21, 24, t), c[1] + Math.sin(a) * r, (j < 26 ? 0.17 : 0.34) * (1 - ph) * ss(21, 22, t), [C('#b9b5ae'), C('#7fd35a'), C('#8a5a36')][j % 3], t + j); }
  if (B_l && t < 34.6) for (let j = 0; j < 40; j++) { const ph = (t * 0.8 + HR[j + 1200]) % 1, a = HR[j + 1300] * 6.283, r = B_l.rx * (1 + ph * 0.25); if (t < 32) drop(B_l.s + Math.cos(a) * r * 0.8, B_l.y - B_l.ry * (0.6 + ph * 0.8), B_l.l + Math.sin(a) * r * 0.8, 0.4 * (1 - ph) * ss(T_POND, T_POND + 0.5, t), WA[j % 4]); else if (j < 16) drop(B_l.s + Math.sin(t * 1.3) * 1.2 + Math.sin(j * 3 + t * 3) * 0.6, B_l.y + 1 + ph * 6.4, B_l.l + 3.4, 0.28 * (0.4 + HR[j]) * (ph > 0.9 ? 0 : 1), C('#eaf8ff')); }
  { const a = t - T_ACHOO; if (a > 0 && a < 1.2) { for (let j = 0; j < 90; j++) { const h = HR[j + 1500], an = (HR[j + 1600] - 0.5) * 1.0, b = (HR[j + 1700] - 0.5) * 1.0; const d = (1 - Math.exp(-a * 5)) * (4 + h * 14); drop(11.5 + d * Math.cos(an), 49.5 + d * Math.sin(b) + a * 1, 19.5 + d * Math.sin(an), 0.45 * (0.5 + h) * (1 - a / 1.2), SNZ[j % 3]); } for (let j = 0; j < 18; j++) { const b = a - j * 0.022; if (b > 0) puff(9 - 38 * b, 48.5 + 4 * b, 18, 1.3 + j * 0.05, 0.8 * (1 - j / 18), '#ffffff'); } const c = t - T_ACHOO - 0.2; if (c > 0 && c < 0.6) for (let j = 0; j < 46; j++) { const an = j * 2.4, d = Math.sqrt(j / 46) * 8 + (1 - Math.exp(-c * 5)) * (3 + HR[j] * 12); puff(-10 + Math.cos(an) * d * 1.3, 48.5 + Math.sin(an) * d * 0.75, 15 + Math.sin(j) * 3, (1.6 + HR[j + 9] * 1.6) * (1 - ss(0.05, 0.6, c)), 1, '#ffffff'); } } }
  const splashAt = (s, l, ts) => { const a = t - ts; if (a < 0 || a > 0.7) return; for (let j = 0; j < 9; j++) { const an = j * 0.7 + s, v = 3 + HR[j + 30] * 4; drop(s + Math.cos(an) * v * a, 0.3 + (9 + HR[j + 70] * 7) * a - 17 * a * a, l + Math.sin(an) * v * a, 0.5 * (1 - a / 0.7), WA[j % 4]); } };
  if (t > 84.4 && t < 90.5) { SHEEP.forEach(S => { if (S.q.ts && S.q.vis) splashAt(S.q.s, S.q.l, S.q.ts); }); splashAt(8.5, 0.5, 86.25); }
  // villagers
  let si = 0; const spr = (p, s, tex, op = 1) => { if (si >= sprites.length) return; const m = sprites[si++]; m.visible = true; m.position.copy(p); m.scale.setScalar(s); m.material.opacity = op; if (m.material.map !== tex) { m.material.map = tex; m.material.needsUpdate = true; } };
  const BO = bob(t), st = 1 + (BO.stretch || 0), KN = [-1, 1].map(s => [BO.s + s * 1.72, BO.y + 3.75 * st, BO.l + 0.4]);
  houses.forEach((h, k) => { if (h.q.str) { for (const s of [-4, 4]) str(KN[k % 2], hPt(h.q, [s, 0.3, 3]), 1.5); } }); SHEEP.forEach((S, j) => { if (S.q.str) str(KN[j % 2], [S.q.s, S.q.y + 0.9, S.q.l]); });
  for (let i = 0; i < N; i++) {
    const v = V[i], o = state(i, t); v.o = o; v.root.visible = o.vis !== false && !(HV && HV.has(i)); if (!v.root.visible) continue; v.root.rotation.order = 'YXZ'; v.root.rotation.set(o.rx || 0, Math.PI / 2 - o.h, o.rz || 0); const p = SL(o.s, o.l, o.y);
    if (o.bed) { const b = o.bed, e = new THREE.Euler(b.rx, YAW + b.ry, b.rz, 'YXZ'); const q = new THREE.Quaternion().setFromEuler(e).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0))); v.root.quaternion.copy(q); const c = V3(0, 1.3, 0.9).applyEuler(new THREE.Euler(b.rx, b.ry, b.rz, 'YXZ')); p.copy(SL(b.s + c.x, b.l + c.z, b.y + c.y)); v.root.position.copy(p); }
    else if (o.rx || o.rz) { const c = PIV.clone().applyEuler(v.root.rotation); v.root.position.copy(p).add(PIV).sub(c); } else v.root.position.copy(p);
    const sq = (1 - 0.3 * (o.squash || 0)) * (1 + (o.stretch || 0)); v.root.scale.set(1.0 / Math.sqrt(sq), sq, 1.0 / Math.sqrt(sq)); if (o.splat) v.root.scale.z = 0.5;
    const mv = o.sp > 1, ph = o.w, sit = o.sit, pre = o.fk === 'pre' ? 0.5 : 0;
    v.body.position.y = (mv ? Math.abs(Math.sin(ph)) * 0.5 : Math.sin(t * 2.2 + v.seed) * 0.04) - (sit ? 0.6 : 0); v.body.rotation.set(0, 0, 0); v.body.children[0].scale.set(1 + pre * 0.4, 1.05 + pre * 0.2, 0.95 + pre * 0.5); v.body.children[1].scale.set(1 + pre * 0.4, 1 + pre * 0.4, 1);
    v.skinMat.color.copy(v.skin0); v.tunicMat.color.copy(v.tunic0);
    const [aL, aR] = v.arms; aL.rotation.set(0, 0, 0); aR.rotation.set(0, 0, 0); let hx = -0.32 - (o.look || 0) * 0.5, hz = o.hz || 0;
    switch (o.pose) {
      case 'panic': aL.rotation.z = -2.5 + Math.sin(t * 24 + i) * 0.35; aR.rotation.z = 2.5 + Math.sin(t * 24 + i + 1) * 0.35; break;
      case 'cheer': aL.rotation.z = -2.6 + Math.sin(t * 14 + i) * 0.3; aR.rotation.z = 2.6 - Math.sin(t * 14 + i) * 0.3; break;
      case 'wave': aR.rotation.z = 2.6 + Math.sin(t * 13) * 0.45; aL.rotation.z = -0.5; break;
      case 'float': aL.rotation.z = -1.15 + Math.sin(t * 2 + i) * 0.25; aR.rotation.z = 1.15 + Math.sin(t * 2 + i + 1) * 0.25; break;
      case 'swim': { const k = Math.sin(t * 6 + i); aL.rotation.set(-1.3, 0, -0.7 - k * 0.8); aR.rotation.set(-1.3, 0, 0.7 + k * 0.8); break; }
      case 'trail': aL.rotation.set(-1.5, 0, -0.25); aR.rotation.set(-1.5, 0, 0.25); break;
      case 'reach': { const k = Math.sin(t * 14); aL.rotation.set(-2.5 + k * 0.4, 0, -0.1); aR.rotation.set(-2.5 - k * 0.4, 0, 0.1); break; }
      case 'hug': aL.rotation.set(-1.5, 0, 0.35); aR.rotation.set(-1.5, 0, -0.35); break;
      case 'hang': aL.rotation.z = -2.72; aR.rotation.z = 2.72; break;
      case 'belly': aL.rotation.set(-0.9, 0, 0.5 + Math.sin(t * 18) * 0.1); aR.rotation.set(-0.9, 0, -0.5 - Math.sin(t * 18) * 0.1); break;
      case 'hold1': aR.rotation.set(-1.25, 0, 0); aL.rotation.set(-1.35, 0, 0.35); break;
      case 'reel': { const k = t * 16; aR.rotation.set(-1.5 + Math.sin(k) * 0.25, 0, -0.1 + Math.cos(k) * 0.25); aL.rotation.set(-1.5, 0, 0.3); break; }
      case 'cast': { const k = ss(T_CAST - 0.12, T_CAST + 0.1, t); aL.rotation.x = aR.rotation.x = lerp(-2.9, -1.5, k); v.body.rotation.x = lerp(-0.3, 0.3, k); break; }
      case 'toss': { const k = ss(0, 0.2, o.tt); aL.rotation.set(-1.4, 0, 0.3); aR.rotation.set(lerp(-1.2, -3.2, k), 0, 0.2); break; }
      case 'flat': aL.rotation.z = -2.2; aR.rotation.z = 2.2; break;
      default: if (mv) { aL.rotation.x = Math.sin(ph) * 0.8; aR.rotation.x = -Math.sin(ph) * 0.8; }
    }
    const sock = i === BOBI && t >= 13.2; v.feet.forEach((ft, s) => { const lf = mv ? Math.max(0, Math.sin(ph + s * Math.PI)) * 0.6 : 0; const kk = o.foot || o.kick ? Math.sin(t * 17 + s * Math.PI) * 0.45 : 0; const lg = o.leg || 0; const loose = o.pose === 'float' || o.pose === 'swim' ? Math.sin(t * 5 + s * Math.PI + i) * 0.25 : 0; ft.position.set((s ? 1 : -1) * (o.pose === 'flat' ? 0.95 : 0.55), 0.3 + lf + (sit ? 0.15 : -lg) + (o.foot ? Math.abs(kk) : 0), 0.1 + (mv ? Math.sin(ph + s * Math.PI) * 0.45 : 0) + (sit ? 0.9 + lg : 0) + kk + loose); ft.material = sock ? sockM : darkMat; ft.visible = !(i === BOBI && t >= 13.2 && t < T_POP); });
    if (i === BOBI) legM.forEach((L, s) => { const lg = o.leg || 0; const bo = t >= 13.2 && t < T_POP; L.visible = lg > 0 || (bo && !sit) || (bo && sit); if (!L.visible) return; const x = s ? 0.55 : -0.55; const f = v.feet[s].position; if (sit) { link(L, [x, 0.75, 0.3], bo ? [x * 1.5, 0.8, 1.6] : [f.x, f.y, f.z]); } else link(L, [x, 0.9, 0], bo ? [x * 1.6, -(t < 15.9 ? 0 : (o.y - DY) / v.root.scale.y) + 0.6, 0.1] : [f.x, f.y, f.z]); });
    let fk = o.fk; if (!fk) fk = ((t + v.seed * 3) % 9 < 1.5 && !mv) ? 'happy' : ((t + v.blink) % 3.7 < 0.13 ? 'blink' : 'calm'); if (v.faceMat.map !== FACES[fk]) { v.faceMat.map = FACES[fk]; v.faceMat.needsUpdate = true; }
    v.head.rotation.set(o.bed ? -0.1 : hx, 0, hz);
    if (o.bub && o.bt > 0) { v.bub.visible = true; if (v.bub.material.map !== BUB[o.bub]) { v.bub.material.map = BUB[o.bub]; v.bub.material.needsUpdate = true; } const s = 2.6 * backOut(o.bt / 0.25); v.bub.scale.set(s, s, 1); v.bub.position.set(0.8, 7.3, 0); } else v.bub.visible = false;
    if (o.stars) for (let j = 0; j < 3; j++) { const a = t * 4 + j * 2.09; spr(V3(p.x + Math.cos(a) * 1.8, o.y + (sit ? 5.2 : 5.9), p.z + Math.sin(a) * 1.8), 1.1, starTex); }
    if (o.zz) for (let j = 0; j < 3; j++) { const q = (t * 0.6 + j / 3) % 1; const c = SL(o.s - 1.2 + q * 1.5 + Math.sin(q * 7) * 0.5, o.l - 2, o.y + 5 + q * 6); spr(c, 1.1 + q * 1.7, zTex, q > 0.8 ? (1 - q) * 5 : 1); }
    if (o.notes) for (let j = 0; j < 3; j++) { const q = (t * 0.55 + j / 3) % 1; spr(SL(o.s + 1.6 + Math.sin(q * 6 + j) * 0.6, o.l + 1, o.y + 4.4 + q * 5), 1.5 * Math.min(1, q * 5), noteTex, q > 0.8 ? (1 - q) * 5 : 1); }
    if (o.str) { const c = V3(0, 0.9, 0).applyEuler(new THREE.Euler(o.rx || 0, 0, o.rz || 0)); if ((n !== 33 && n !== 34) || i % 3 === 0) str(KN[(i / 3 | 0) % 2], [o.s, o.y + (Math.cos(o.rz || 0) < 0 ? 3 : 1.1), o.l], n === 33 || n === 34 ? 0.8 : 1); }
    if (o.tie) str(o.tie, [o.s, o.y + 1.2, o.l], 1.4); if (o.ts) splashAt(o.s, o.l, o.ts);
  }
  if (t >= 10.35 && t < 11.0) for (let j = 0; j < 14; j++) { const a = clamp((t - 10.35) * 2.2 - j * 0.05, 0, 1); if (a > 0 && a < 1) drop(lerp(BS + 5.8, BS + 1.2, a), lerp(DY + 2.6, DY + 3.2, a) + 1.6 * Math.sin(a * Math.PI), lerp(1.4, 1.0, a), 0.26, WA[j % 4]); }
  for (const [M, n_] of [[crumbI, ci], [dropI, di]]) { for (let j = n_; j < CRN; j++) M.setMatrixAt(j, ZERO_M); M.instanceMatrix.needsUpdate = true; M.instanceColor.needsUpdate = true; } for (let j = strN; j < NSTR; j++) strI.setMatrixAt(j, ZERO_M); strI.instanceMatrix.needsUpdate = true;
  for (let j = pi; j < puffs.length; j++) puffs[j].visible = false; for (let j = si; j < sprites.length; j++) sprites[j].visible = false;
}
// Which houses / trees / villagers block the camera is decided ONCE per shot (sampled over the whole shot), so nothing can pop mid-shot.
const HID = {};  const KEEPH = { 13: [MH], 14: [MH], 20: [SPH], 31: [MH], 40: [MH] }, NOHIDE = [0, 3, 12, 22, 23, 32, 37, 38], KEEPV = { 12: 1, 17: 1 };
function hidden(n) {
  if (HID[n]) return HID[n]; const H = HID[n] = { h: new Set(), t: new Set(), v: new Set(), sh: new Set() }; const a = n ? SHOTS[n - 1] : 0, b = SHOTS[n] ?? TOTAL; const wide = NOHIDE.includes(n);
  for (let q = 0; q <= 10; q++) { const t = lerp(a, b - 0.02, q / 10), st = simTime(t); update(st, t); shot(t, st); camera.updateMatrixWorld(); const cp = camera.position.clone(), dir = V3(); camera.getWorldDirection(dir); const FD = cp.distanceTo(FOCUS), tf = Math.tan(camera.fov * Math.PI / 360);
    const blocks = (p, r, frac, wd = 0.95) => { const v = p.clone().sub(cp), al = v.dot(dir); if (al < -r || al > FD * frac) return false; return v.sub(dir.clone().multiplyScalar(al)).length() < al * tf * wd + r; };
    houses.forEach((h, k) => { if ((KEEPH[n] || []).includes(k) || !h.vis) return; const p = h.outer.position.clone(); p.y += 4; if (p.distanceTo(cp) < 22 || (!wide && blocks(p, 6, 0.85))) H.h.add(k); });
    window.TREEINST.forEach((T, k) => { const p = V3(T.x, 6, T.z); if (Math.hypot(T.x - cp.x, T.y || 0, T.z - cp.z) < 24 && cp.y < 40 || (!wide && blocks(p, 3, 0.95))) H.t.add(k); });
    V.forEach((v, i) => { if (SPECIAL.includes(i) || !v.root.visible) return; const p = v.root.position.clone(); p.y += 3; if (p.distanceTo(cp) < (n === 14 ? 40 : 17) || (!wide && blocks(p, 2.4, 0.8, KEEPV[n] ? 0.2 : 0.8)) || ((n === 13 || n === 14) && Math.hypot(v.root.position.x - houses[MH].base.x, v.root.position.z - houses[MH].base.z) < 20) || ((n === 13 || n === 14) && (() => { const m = V[MIKEI].root.position.clone(); m.y += 3; const a = m.project(camera), b = p.clone().project(camera); return Math.abs(a.x - b.x) < 0.5 && Math.abs(a.y - b.y) < 0.24; })())) H.v.add(i); });
    SHEEP.forEach((S, i) => { if (!S.q.vis || !i) return; const p = SL(S.q.s, S.q.l, S.q.y + 2); if (n !== 21 && (p.distanceTo(cp) < (n === 14 ? 40 : 17) || (!wide && blocks(p, 2.4, 0.8)))) H.sh.add(i); }); }
  return H;
}
let curH = -1; const hideOccluders = (t, st) => { const n = shotN(t); if (!HID[n]) HV = null; const H = hidden(n); HV = H.v; update(st, t); shot(t, st); if (curH !== n) { curH = n; const dirty = new Set(); window.TREEINST.forEach((T, k) => { T.hidden = H.t.has(k); T.parts.forEach(([m, i, mx]) => { m.setMatrixAt(i, T.hidden ? ZERO_M : mx); dirty.add(m); }); }); dirty.forEach(m => m.instanceMatrix.needsUpdate = true); } H.h.forEach(k => houses[k].outer.visible = false); H.v.forEach(i => V[i].root.visible = false); H.sh.forEach(i => SHEEP[i].g.visible = false); };
window.renderFrame = (f) => {
  const t = f / FPS, st = simTime(t); if (t >= COLD && t < CARD) { drawOverlay(t); return out.toDataURL('image/jpeg', 0.92); }
  hideOccluders(t, st);
  if (shakeAmt > 0.02) { camera.position.x += Math.sin(t * 71) * shakeAmt; camera.position.y += Math.sin(t * 53) * shakeAmt; }
  renderer.render(scene, camera); octx.drawImage(renderer.domElement, 0, 0); drawOverlay(t); return out.toDataURL('image/jpeg', 0.92);
};
window.READY = true;
// debug: crowd / houses / trees in view, to catch things popping mid-shot
window.visSet = (f) => { const t = f / FPS, st = simTime(t); hideOccluders(t, st); camera.updateMatrixWorld(); const fr = new THREE.Frustum(); fr.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); const sp = (p, r) => fr.intersectsSphere(new THREE.Sphere(p, r)); const o = { shot: shotN(t), v: {} }; V.forEach((v, i) => { if (sp(v.root.position.clone().setY(v.root.position.y + 3), 1)) o.v['v' + i] = v.root.visible; }); houses.forEach((h, i) => { if (sp(h.outer.position, 4)) o.v['h' + i] = h.outer.visible; }); return o; };
