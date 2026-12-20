// ================= GIANT CAT EPISODE =================
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const C = h => new THREE.Color(h);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const U = V3(D.U[0], 0, D.U[1]), A = V3(D.A[0], 0, D.A[1]);   // U = screen right (s), A = camera side (l)
const SL = (s, l, h = 0) => V3(U.x * s + A.x * l, h, U.z * s + A.z * l);
const YAW = Math.atan2(A.x, A.z);
const FW = h => { const c = Math.cos(h), s = Math.sin(h); return Math.atan2(U.z * c + A.z * s, U.x * c + A.x * s); };
const TOTAL = 72.8, NF = Math.round(TOTAL * FPS);
const COLD = 3.3, CARD = 4.0;
const T_SNATCH = 9.0, T_LAND = 14.55, T_LEAP = 24.7, T_POUNCE = 25.35, T_FALLH = 33.3, T_SPL = 34.35, T_FLING = 37.9, T_HORK = 42.25, T_STEVE = 43.75, T_FLOP = 54.5, T_FLAT = 55.2, T_SN2 = 68.15, T_WAKE = 70.45, T_CAST = 1e9, T_POP = 1e9;
const simTime = t => t < 1.75 ? 22.3 + t * 0.9 : t < COLD ? 24.62 + (t - 1.75) * 0.5 : t < CARD ? 4 : t;
const BOBI = 0, TIMI = 1, MIKEI = 3, STEVEI = 4;
const SPECIAL = [BOBI, TIMI, MIKEI, STEVEI];
const HSL = houses.map(h => [h.base.x * U.x + h.base.z * U.z, h.base.x * A.x + h.base.z * A.z]);
const MH = D.mikeH, INNER = D.inner, EN = [U.z, A.z];   // EN = direction over the cliff edge
const G = new THREE.Group(); G.rotation.y = YAW; scene.add(G);
const hrg = mulberry(5); const HR = Array.from({ length: 4001 }, () => hrg());
const mesh = (geo, mat, p, par = G, sh = true) => { const m = new THREE.Mesh(geo, mat); if (p) m.position.set(...p); m.castShadow = sh; par.add(m); return m; };
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
//@@LOOKS
//@@SHEEP
//@@HAND
//@@CLOUDS
const skyC = [[-90, 120, -190, 16], [70, 140, -200, 18], [-20, 165, -220, 17], [130, 118, -170, 13], [-150, 130, -150, 14], [14, 150, -90, 12]].map(a => mkCloud(...a));
function link(m, a, b) { const p = V3(...a), q = V3(...b), d = q.clone().sub(p); m.position.copy(p).add(q).multiplyScalar(0.5); m.scale.set(1, Math.max(0.01, d.length()), 1); m.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); }

// ---------- THE CAT (local space: +z = forward, +y = up) ----------
const OR = '#ff9d3d', ORD = '#e2711d', CREAM = '#fff4e2', PINK = '#ff8fa0', INK = '#2a1a22';
const furTex = (() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d'); x.fillStyle = OR; x.fillRect(0, 0, 1024, 512);
  x.fillStyle = CREAM; x.beginPath(); x.ellipse(256, 256, 120, 300, 0, 0, 7); x.fill();
  x.strokeStyle = ORD; x.lineCap = 'round'; for (let i = 0; i < 4; i++) { const y = 120 + i * 88; x.lineWidth = 34; x.beginPath(); x.moveTo(768 - 150, y + 8); x.quadraticCurveTo(768, y - 20, 768 + 150, y + 8); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; })();
const furM = new THREE.MeshToonMaterial({ map: furTex, gradientMap: grad }), orM = toon(OR), ordM = toon(ORD), crM = toon(CREAM), pkM = toon(PINK), inkM = new THREE.MeshBasicMaterial({ color: INK });
const bodyG = new THREE.SphereGeometry(1, 48, 32); bodyG.rotateX(Math.PI / 2);
const CAT = new THREE.Group(); G.add(CAT);
const cR = mesh(bodyG, furM, null, CAT), cB = mesh(bodyG, furM, null, CAT), cC = mesh(bodyG, furM, null, CAT); for (const m of [cR, cB, cC]) m.receiveShadow = true;
const PAWS = []; for (let i = 0; i < 4; i++) { const g = new THREE.Group(); CAT.add(g); const b = mesh(new THREE.SphereGeometry(5.6, 24, 16), crM, [0, 0, 0], g); b.scale.set(1, 0.72, 1.15); const toes = []; for (let j = 0; j < 4; j++) toes.push(mesh(new THREE.SphereGeometry(2.1, 16, 12), crM, [0, 0, 0], g)); const leg = mesh(new THREE.CylinderGeometry(4.7, 5.0, 1, 20), orM, null, CAT); const kn = mesh(new THREE.SphereGeometry(i < 2 ? 6.2 : 10, 24, 16), orM, null, CAT); PAWS.push({ g, toes, leg, kn }); }
const HEAD = new THREE.Group(); HEAD.rotation.order = 'YXZ'; CAT.add(HEAD);
const HX = 17, HY = 14.2, HZ = 14.2;
mesh(new THREE.SphereGeometry(1, 48, 32), orM, null, HEAD).scale.set(HX, HY, HZ);
const EARS = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * 10.2, 10.2, 0); e.rotation.z = -s * 0.38; HEAD.add(e); const a = mesh(new THREE.ConeGeometry(5.6, 11, 24), orM, [0, 4, 0], e); a.scale.z = 0.55; const b = mesh(new THREE.ConeGeometry(3.6, 7.6, 20), pkM, [0, 3.5, 1.5], e, false); b.scale.z = 0.5; return e; });
for (const s of [-1, 1]) { const m = mesh(new THREE.SphereGeometry(1, 24, 18), crM, [s * 3.6, -5.0, 11.6], HEAD); m.scale.set(5, 4, 4.2); for (let j = 0; j < 3; j++) { const w = mesh(new THREE.CylinderGeometry(0.1, 0.2, 15, 5), new THREE.MeshBasicMaterial({ color: '#ffffff' }), [s * 14, -4.6 + (j - 1) * 1.9, 11.5], HEAD, false); w.rotation.z = s * (Math.PI / 2 - (j - 1) * 0.16) ; w.rotation.y = -s * 0.2; } const tu = mesh(new THREE.ConeGeometry(2.6, 7, 12), orM, [s * 16.5, -4, 0], HEAD); tu.rotation.z = -s * 1.9; tu.scale.z = 0.6; }
const nose = mesh(new THREE.SphereGeometry(1, 18, 12), pkM, [0, -2.6, 15.3], HEAD, false); nose.scale.set(2.1, 1.4, 1.1);
const MOUTH = mesh(new THREE.SphereGeometry(1, 24, 18), toon('#7a2030'), [0, -9.6, 10.6], HEAD, false), TONG = mesh(new THREE.SphereGeometry(1, 20, 14), pkM, [0, -11, 11.8], HEAD, false);
const FANG = [-1, 1].map(s => { const f = mesh(new THREE.ConeGeometry(0.8, 2.6, 10), toon('#ffffff'), [s * 2.8, -8.6, 14], HEAD, false); f.rotation.x = Math.PI; return f; });
const CF = {}; { const mk = draw => { const c = document.createElement('canvas'); c.width = 1024; c.height = 640; const x = c.getContext('2d'); x.lineCap = x.lineJoin = 'round';
    x.strokeStyle = ORD; x.lineWidth = 34; for (const [dx, l] of [[0, 120], [-90, 84], [90, 84]]) { x.beginPath(); x.moveTo(512 + dx, 8); x.lineTo(512 + dx * 0.8, l); x.stroke(); }
    draw(x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
  const E = [296, 728], Y = 318;
  const eye = (x, e, w, px = 0, py = 0, lid = 0, R_ = 118) => { x.save(); x.beginPath(); x.arc(e, Y, R_, 0, 7); x.fillStyle = '#b6ee5c'; x.fill(); x.clip(); x.fillStyle = '#7ccf3a'; x.beginPath(); x.arc(e, Y - 40, R_ * 1.02, 0, 7); x.fill(); x.fillStyle = '#b6ee5c'; x.beginPath(); x.arc(e, Y + 26, R_ * 0.96, 0, 7); x.fill(); x.fillStyle = INK; x.beginPath(); x.ellipse(e + px, Y + py, w, 96, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(e + px * 0.8 + 34, Y + py * 0.7 - 44, 25, 0, 7); x.fill(); x.beginPath(); x.arc(e + px * 0.8 - 30, Y + py * 0.7 + 40, 12, 0, 7); x.fill(); if (lid) { x.fillStyle = OR; x.fillRect(e - 140, Y - 140, 280, 262 * lid); x.strokeStyle = INK; x.lineWidth = 16; x.beginPath(); x.moveTo(e - 130, Y - 140 + 262 * lid); x.lineTo(e + 130, Y - 140 + 262 * lid); x.stroke(); } x.restore(); x.strokeStyle = INK; x.lineWidth = 15; x.beginPath(); x.arc(e, Y, R_, 0, 7); x.stroke(); };
  const arcE = (x, e, up) => { x.strokeStyle = INK; x.lineWidth = 24; x.beginPath(); if (up) x.arc(e, Y + 44, 88, Math.PI * 1.13, Math.PI * 1.87); else x.arc(e, Y - 50, 92, Math.PI * 0.14, Math.PI * 0.86); x.stroke(); };
  const two = (...a) => mk(x => E.forEach(e => eye(x, e, ...a)));
  CF.slit = two(26); CF.mid = two(52); CF.wide = two(90); CF.big = mk(x => E.forEach(e => eye(x, e, 100, 0, 0, 0, 132))); CF.right = two(48, 46, 18); CF.left = two(48, -46, 18); CF.down = two(60, 0, 34); CF.bored = two(34, 0, 10, 0.45); CF.sleepy = two(50, 0, 24, 0.66); CF.up = two(60, 0, -36);
  CF.happy = mk(x => E.forEach(e => arcE(x, e, true))); CF.sleep = mk(x => E.forEach(e => arcE(x, e, false)));
  CF.cross = mk(x => { eye(x, E[0], 84, 34, 22, 0, 130); eye(x, E[1], 84, -34, 22, 0, 130); }); CF.one = mk(x => { eye(x, E[1], 50, -20, 10, 0.2); arcE(x, E[0], false); });
  CF.hork = mk(x => { for (const s of [-1, 1]) { const e = 512 + s * 216; x.strokeStyle = INK; x.lineWidth = 26; x.beginPath(); x.moveTo(e + s * 84, Y - 74); x.lineTo(e - s * 60, Y); x.lineTo(e + s * 84, Y + 74); x.stroke(); } }); }
const cfM = new THREE.MeshToonMaterial({ map: CF.slit, transparent: true, gradientMap: grad, depthWrite: false });
const cface = new THREE.Mesh(new THREE.SphereGeometry(1.008, 48, 32, Math.PI / 2 - 0.98, 1.96, Math.PI / 2 - 0.92, 1.34), cfM); cface.scale.set(HX, HY, HZ); HEAD.add(cface);
const tailM = mesh(new THREE.BufferGeometry(), new THREE.MeshToonMaterial({ gradientMap: grad, map: spriteTex((x, w, h) => { for (let i = 0; i < 12; i++) { x.fillStyle = i > 9 ? CREAM : i % 2 ? ORD : OR; x.fillRect(i * w / 12, 0, w / 12 + 1, h); } }, 512, 16) }), null, CAT), tailT = mesh(new THREE.SphereGeometry(3.55, 20, 14), crM, null, CAT);
const PO = {
  sit: { R: [0, 15, -10, 19.5, 16, 17], B: [0, 24, -4, 16.8, 19, 15], C: [0, 31, 1, 14.5, 15, 13], H: [0, 50, 6], P: [[-7, 4, 14], [7, 4, 14], [-17, 4, 9], [17, 4, 9]], T: [[0, 6, -24], [24, 4, -24], [35, 4, -4], [27, 5, 15]] },
  crouch: { R: [0, 21, -30, 18, 17, 18], B: [0, 15, -14, 16, 13, 20], C: [0, 13, 2, 14.5, 12, 14], H: [0, 21, 18], P: [[-12, 4, 22], [12, 4, 22], [-18, 4, -24], [18, 4, -24]], T: [[0, 28, -44], [0, 42, -54], [5, 56, -56], [12, 64, -50]] },
  leap: { R: [0, 28, -26, 16, 15, 19], B: [0, 29, -8, 15, 13, 20], C: [0, 31, 8, 14, 13, 14], H: [0, 38, 24], P: [[-21, 30, 40], [21, 30, 40], [-13, 14, -50], [13, 14, -50]], T: [[0, 30, -42], [0, 36, -56], [4, 46, -66], [8, 60, -70]] },
  dangle: { R: [0, 10, 0, 16, 15, 14], B: [0, 22, 0, 13.5, 17, 12], C: [0, 33, 2, 12.5, 12, 12], H: [0, 46, 6], P: [[-11, 22, 15], [11, 22, 15], [-12, -6, 12], [12, -6, 12]], T: [[0, 5, -12], [5, -6, -6], [8, -18, 2], [5, -27, 10]] },
  sleep: { R: [0, 13, -20, 24, 17, 21], B: [0, 14, 1, 23.5, 18, 27], C: [0, 12.5, 20, 20, 15, 18], H: [1, 14.4, 43], P: [[8, 4, 57], [25, 4, 29], [-18, 4, -14], [22, 4, -18]], T: [[4, 7, -38], [26, 5, -47], [40, 5, -28], [40, 5, 0]] } };
const lerpPo = (a, b, k) => k <= 0 ? a : k >= 1 ? b : { R: mix3(a.R, b.R, k), B: mix3(a.B, b.B, k), C: mix3(a.C, b.C, k), H: mix3(a.H, b.H, k), P: a.P.map((p, i) => mix3(p, b.P[i], k)), T: a.T.map((p, i) => mix3(p, b.T[i], k)) };
const copyPo = p => JSON.parse(JSON.stringify(p));
const HOME = [0, -62], ECAT = [113, -12], SLP = [2, -4];
const PUSH = t => 2.2 * ss(30.1, 30.5, t) + 2.8 * ss(31.9, 32.3, t) + 3.4 * ss(32.75, 33.2, t) + 4.5 * ss(33.2, 33.45, t);
const breathe = t => 0.045 * Math.sin(t * 2.1);
function cat(t) {
  const o = { s: HOME[0], l: HOME[1], y: 0, yaw: 0, hy: 0, hx: 0, hz: 0, f: 'slit', mo: 0, sq: 0, vis: true, po: null, spread: 0 };
  const tw = (p, a = 1) => { const q = copyPo(p); q.T[2][1] += Math.max(0, Math.sin(t * 2.4)) * 5 * a; q.T[3][1] += Math.max(0, Math.sin(t * 2.4 - 0.6)) * 11 * a; q.T[3][0] += Math.sin(t * 1.9) * 4 * a; return q; };
  if (t < 12.1) { o.vis = false; return o; }
  if (t < 14.3) { const k = ss(12.1, 13.5, t); o.y = lerp(150, 82, k); o.po = copyPo(PO.dangle); const w = Math.sin(t * 2.6) * 0.09; o.hz = w; for (const i of [2, 3]) o.po.P[i][0] += Math.sin(t * 2.6 - 0.5) * 2.5; o.po.T[3][0] += Math.sin(t * 2.6 - 1) * 7; o.rz = w; o.f = t < 13.3 ? 'bored' : t < 13.42 ? 'sleep' : 'mid'; return o; }
  if (t < 17.3) { const x = t - T_LAND; o.y = x < 0 ? -x * 200 : 0; o.po = tw(PO.sit); o.sq = x > 0 ? 0.3 * Math.exp(-x * 6) * Math.cos(x * 16) : -0.12; o.f = t < 15.3 ? 'wide' : t < 15.42 ? 'sleep' : t < 16.6 ? 'down' : 'slit'; o.hx = 0.34 * ss(15, 15.5, t); o.hz = 0.24 * ss(15.6, 16, t); return o; }
  if (t < 19.1) { o.po = tw(PO.sit); const k = Math.sin((t - 17.3) * 6); o.hy = k * 0.45; o.hx = 0.32; o.f = k > 0.25 ? 'right' : k < -0.25 ? 'left' : 'wide'; return o; }
  if (t < 22.2) { o.po = lerpPo(PO.sit, PO.crouch, ss(20.9, 21.7, t)); o.hx = lerp(0.14, 0.05, ss(20.9, 21.6, t)); o.f = t < 20.0 ? 'slit' : t < 20.5 ? 'mid' : t < 21 ? 'wide' : 'big'; return o; }
  if (t < T_LEAP) { const w = t > 22.7 ? Math.sin((t - 22.7) * 15) : 0; o.po = copyPo(PO.crouch); o.po.R[0] += w * 5; o.po.B[0] += w * 2; o.po.R[1] += 3 + Math.abs(w) * 2; o.po.T.forEach((p, i) => p[0] += w * (5 - i * 4)); o.po.H[1] -= 2.5; o.l = -50; o.f = 'big'; o.hx = 0.05; o.hz = -w * 0.03; return o; }
  if (t < T_POUNCE + 0.05) { const k = clamp((t - T_LEAP) / (T_POUNCE - T_LEAP), 0, 1); o.po = lerpPo(PO.crouch, PO.leap, ss(0, 0.35, k)); o.l = lerp(-50, 2, k); o.y = 13 * Math.sin(k * Math.PI * 0.92); o.f = 'big'; o.mo = 0.75; o.hx = 0.12; return o; }
  if (t < 28.3) { o.po = tw(PO.crouch, 0.5); o.l = -22; o.po.P[1] = [4, 4, 26]; o.f = t % 1.9 < 0.12 ? 'sleep' : 'down'; o.hx = 0.35; o.hz = 0.2 * Math.sin(t * 1.5); o.spread = 1; return o; }
  if (t < 35.6) { o.s = ECAT[0]; o.l = ECAT[1]; o.yaw = 0.12; o.po = tw(PO.sit); o.po.T.forEach(p => p[0] *= -1); const p = PUSH(t), hs = 150 + EN[0] * p, hl = EN[1] * p; const touch = (a, b, c, d) => ss(a, b, t) * (1 - ss(c, d, t)); const k = Math.max(touch(29.5, 30.1, 30.6, 31), touch(31.3, 31.9, 32.4, 32.7), ss(32.62, 32.8, t) * (1 - ss(33.9, 34.4, t)));
      const lift = [27, 19, 17], tgt = [hs - 9.2 - o.s, 5.5, hl + 3 - o.l]; o.po.P[1] = mix3(t < 29.3 ? PO.sit.P[1] : lift, tgt, k); if (t < 29.5) o.po.P[1] = mix3(PO.sit.P[1], lift, ss(29, 29.5, t)); if (t > 34) o.po.P[1] = mix3(o.po.P[1], PO.sit.P[1], ss(34.2, 34.7, t));
      o.hy = t < 30.8 ? 0.75 * ss(28.6, 29, t) : t < 33.25 ? 0.75 * (1 - ss(31.1, 31.3, t)) : 0.7 * ss(33.3, 33.5, t) * (1 - ss(34.7, 34.9, t)); o.f = t < 31 ? 'right' : t < 33.3 ? (t > 31.35 && t < 31.5 ? 'sleep' : 'slit') : t < 34.7 ? 'down' : 'bored'; o.hx = t > 33.3 && t < 34.7 ? 0.4 : 0.1; return o; }
  if (t < 40.1) { o.yaw = Math.PI; o.l = -46; o.po = copyPo(PO.sit); const w = t < T_FLING ? Math.sin((t - 35.6) * 4.6) * ss(35.6, 36.3, t) : 1.1; o.po.T = [[0, 7, -24], [w * 8, 12, -38], [w * 18, 24 + Math.abs(w) * 3, -44], [w * 27, 37 - Math.abs(w) * 7, -42]]; o.f = 'bored'; o.hy = w * 0.2; return o; }
  if (t < 45.4) { o.po = tw(PO.sit, 0.6); o.l = -46; const x = (t - 40.1), h = t < T_HORK ? Math.pow(Math.max(0, Math.sin(x * 8.8)), 2) : 0; o.hx = 0.1 + h * 0.3; o.po.H[1] -= h * 4; o.po.H[2] += h * 4; o.f = t < 40.5 ? 'mid' : t < T_HORK + 0.35 ? 'hork' : t < 43.2 ? 'mid' : 'slit'; o.mo = t < 40.5 ? 0 : t < T_HORK ? 0.25 + h * 0.5 : 1 - ss(T_HORK + 0.15, T_HORK + 0.5, t); if (t > 43.2) { o.hz = 0.28 * ss(43.2, 43.6, t); } return o; }
  if (t < 51.3) { o.po = copyPo(PO.crouch); o.l = -34; o.po.R = [0, 16, -28, 19, 15, 19]; o.po.H = [0, 25 + 1.5 * Math.sin(t * 9) * (t > 46.2 ? 0.4 : 0), 19]; o.po.T[3][0] += Math.sin(t * 3) * 12; o.po.T[2][0] += Math.sin(t * 3 + 0.6) * 6; const k = ss(46.6, 47.4, t); o.hx = -0.22 * k; o.hz = 0.22 * k * Math.sin(t * 5); o.f = t < 46.3 ? 'down' : t < 47.2 ? 'sleepy' : 'happy'; if (t > 48.5) { o.po.B[0] += Math.sin(t * 70) * 0.35; o.po.H[0] += Math.sin(t * 64) * 0.3; } return o; }
  if (t < T_FLOP) { o.po = tw(PO.sit, 0.4); o.l = -44; const y = ss(51.5, 52.2, t) * (1 - ss(53.1, 53.6, t)); o.mo = y * 1.25; o.hx = lerp(0.12, -0.3, y) + 0.3 * ss(53.7, 54.4, t); o.f = y > 0.4 ? 'sleep' : t > 53.6 ? (t % 0.9 < 0.3 ? 'sleep' : 'sleepy') : 'sleepy'; o.rz = 0.1 * Math.sin(t * 2.4) * ss(53.3, 53.8, t); return o; }
  // asleep on the town
  const k = t < T_FLAT ? Math.pow(clamp((t - T_FLOP) / (T_FLAT - T_FLOP), 0, 1), 1.6) : 1; o.s = lerp(HOME[0], SLP[0], k); o.l = lerp(-44, SLP[1], k); o.yaw = -Math.PI / 2 * k; o.po = copyPo(lerpPo(PO.sit, PO.sleep, k)); o.y = 10 * Math.sin(k * Math.PI); o.hy = 1.12 * k; o.f = 'sleep'; if (t > T_FLAT) { const x = t - T_FLAT; o.sq = 0.22 * Math.exp(-x * 5) * Math.cos(x * 13); const b = 1 + breathe(t); for (const q of ['R', 'B', 'C']) o.po[q][4] *= b; o.po.T[3][1] += Math.max(0, Math.sin(t * 1.7)) * 3; }
  if (t > T_WAKE) o.f = t < T_WAKE + 0.4 ? 'one' : t < T_WAKE + 0.9 ? 'mid' : 'cross'; if (t > T_SN2 && t < T_WAKE) o.hz = 0.02 * Math.sin(t * 30) * ss(69.9, 70.1, t); return o;
}
function setCat(o, t) {
  CAT.visible = o.vis; if (!o.vis) return; const P_ = o.po; CAT.position.set(o.s, o.y, o.l); CAT.rotation.set(0, o.yaw, o.rz || 0); const sq = 1 - o.sq; CAT.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
  for (const [m, q] of [[cR, P_.R], [cB, P_.B], [cC, P_.C]]) { m.position.set(q[0], q[1], q[2]); m.scale.set(q[3], q[4], q[5]); }
  PAWS.forEach((w, i) => { const p = P_.P[i], sd = i % 2 ? 1 : -1, b = i < 2 ? P_.C : P_.R; w.g.position.set(...p); const j = i < 2 ? [b[0] + sd * b[3] * 0.62, b[1] - b[4] * 0.1, b[2] + b[5] * 0.25] : [b[0] + sd * b[3] * 0.68, Math.max(8, b[1] - b[4] * 0.25), b[2] + b[5] * 0.15]; link(w.leg, j, [p[0], p[1] + 0.5, p[2] - 1.5]); w.kn.position.set(...j); w.toes.forEach((q, n) => { const u = n - 1.5; q.position.set(u * 2.5 + (o.spread && i === 1 ? Math.sign(u) * 1.35 : 0), -0.9, 5.4 - Math.abs(u) * 0.7); }); });
  HEAD.position.set(...P_.H); HEAD.rotation.set(o.hx, o.hy, o.hz); if (cfM.map !== CF[o.f]) { cfM.map = CF[o.f]; cfM.needsUpdate = true; }
  MOUTH.scale.set(4.4, Math.max(0.01, 5.2 * o.mo), 4.4); TONG.scale.set(2.7, Math.max(0.01, 2.6 * o.mo), 3.2); MOUTH.visible = TONG.visible = o.mo > 0.04; FANG.forEach(f => f.visible = o.mo > 0.3); EARS.forEach((e, i) => e.rotation.x = Math.sin(t * 3.1 + i * 2) > 0.94 ? 0.3 : 0);
  const cv = new THREE.CatmullRomCurve3(P_.T.map(p => V3(...p))); tailM.geometry.dispose(); tailM.geometry = new THREE.TubeGeometry(cv, 36, 3.5, 14); tailT.position.set(...P_.T[3]);
}
const tailTip = (t) => { const o = cat(t), p = o.po.T[3], c = Math.cos(o.yaw), s = Math.sin(o.yaw); return [o.s + p[0] * c + p[2] * s, o.y + p[1], o.l - p[0] * s + p[2] * c]; };
// height of the sleeping cat's back at (s,l)
const catTop = (s, l, t) => { const z = -(s - SLP[0]), x = l - SLP[1], b = 1 + breathe(t); let y = 0; for (const q of [PO.sleep.R, PO.sleep.B, PO.sleep.C]) { const e = 1 - ((x - q[0]) / q[3]) ** 2 - ((z - q[2]) / q[5]) ** 2; if (e > 0) y = Math.max(y, q[1] + q[4] * b * Math.sqrt(e)); } return y; };
const HTOP = [SLP[0] - 43, 14.4 + HY - 0.5, SLP[1] + 1];   // top of the sleeping head (s, y, l)

// ---------- props ----------
const wood = toon('#a8703c'), woodD = toon('#7a4b2a');
const mkTable = () => { const g = new THREE.Group(); G.add(g); mesh(new THREE.CylinderGeometry(2.1, 2.1, 0.35, 20), wood, [0, 2.1, 0], g); mesh(new THREE.CylinderGeometry(0.35, 0.6, 2, 10), woodD, [0, 1, 0], g); mesh(new THREE.CylinderGeometry(1.2, 1.2, 0.14, 18), toon('#f4f6ff'), [0, 2.34, 0], g); return g; };
const table = mkTable();
const cheese = new THREE.Group(); G.add(cheese); { const sh = new THREE.Shape(); sh.moveTo(-1.25, -0.85); sh.lineTo(1.45, 0); sh.lineTo(-1.25, 0.85); sh.closePath(); const g = new THREE.ExtrudeGeometry(sh, { depth: 1.15, bevelEnabled: true, bevelSize: 0.08, bevelThickness: 0.08, bevelSegments: 2 }); g.rotateX(-Math.PI / 2); mesh(g, toon('#ffd23a'), null, cheese); for (const [x, y, z, r] of [[-0.4, 0.5, 0.6, 0.26], [0.35, 0.75, 0.36, 0.18], [-0.95, 0.9, 0.78, 0.17], [-0.6, 1.22, -0.2, 0.28], [0.3, 1.22, 0.1, 0.2]]) mesh(new THREE.SphereGeometry(r, 12, 8), toon('#e0a51a'), [x, y, z], cheese, false); }
const mouse = new THREE.Group(); G.add(mouse); const mTail = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V3(0, 0.5, -0.9), V3(0.2, 0.4, -1.8), V3(-0.3, 0.9, -2.5), V3(0.2, 1.5, -2.9)]), 16, 0.1, 6), pkM, null, mouse); const mFeet = [];
{ const gm = toon('#9aa0b4'), lg = toon('#d9dcea'); const b = mesh(new THREE.SphereGeometry(1, 18, 14), gm, [0, 1.0, 0], mouse); b.scale.set(0.9, 1, 1.05); const bl = mesh(new THREE.SphereGeometry(0.8, 16, 12), lg, [0, 0.95, 0.35], mouse); bl.scale.set(0.85, 0.95, 0.9); const h = mesh(new THREE.SphereGeometry(0.85, 18, 14), gm, [0, 2.1, 0.45], mouse); h.scale.set(1, 0.92, 1.1); for (const s of [-1, 1]) { const e = mesh(new THREE.SphereGeometry(0.66, 16, 12), gm, [s * 0.85, 2.9, 0.15], mouse); e.scale.z = 0.35; const i = mesh(new THREE.SphereGeometry(0.46, 14, 10), pkM, [s * 0.85, 2.9, 0.32], mouse, false); i.scale.z = 0.3; mesh(new THREE.SphereGeometry(0.17, 10, 8), inkM, [s * 0.36, 2.28, 1.24], mouse, false); mesh(new THREE.SphereGeometry(0.06, 6, 5), new THREE.MeshBasicMaterial({ color: '#fff' }), [s * 0.36 + 0.05, 2.34, 1.4], mouse, false); const f = mesh(new THREE.SphereGeometry(0.32, 10, 8), pkM, [s * 0.45, 0.2, 0.4], mouse); f.scale.set(0.9, 0.6, 1.4); mFeet.push(f); } mesh(new THREE.SphereGeometry(0.17, 10, 8), pkM, [0, 2.02, 1.42], mouse, false); }
const label = (lines, w, h, bg) => { const c = document.createElement('canvas'); c.width = 512; c.height = 512 * h / w; const x = c.getContext('2d'); x.fillStyle = bg; x.fillRect(0, 0, 512, c.height); x.textAlign = 'center'; x.textBaseline = 'middle'; lines.forEach(([s, fs, y, col]) => { x.font = `${fs}px Lilita`; x.fillStyle = col; x.fillText(s, 256, y * c.height); }); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshToonMaterial({ map: t, gradientMap: grad })); };
const sign = new THREE.Group(); G.add(sign); { mesh(new RoundedBoxGeometry(6.2, 4, 0.4, 3, 0.2), wood, [0, 5.6, 0], sign); mesh(new THREE.CylinderGeometry(0.18, 0.18, 5, 8), woodD, [0, 2.3, -0.1], sign); const p = label([['CAT', 190, 0.34, '#d8342c'], ['PLEASE', 118, 0.76, '#3a2a30']], 5.7, 3.5, '#fff6dd'); p.position.set(0, 5.6, 0.23); sign.add(p); }
const rake = new THREE.Group(); G.add(rake); { mesh(new THREE.CylinderGeometry(0.2, 0.24, 11, 8), wood, [0, 5.5, 0], rake); mesh(new THREE.BoxGeometry(3.6, 0.4, 0.4), toon('#8d93a3'), [0, 11, 0], rake); for (let i = 0; i < 6; i++) mesh(new THREE.ConeGeometry(0.16, 1.4, 6), toon('#8d93a3'), [-1.5 + i * 0.6, 11.7, 0], rake); }
const ballG = new THREE.Group(); G.add(ballG); { const bm = toon('#c9742a'), bd = toon('#a65a1c'); mesh(new THREE.IcosahedronGeometry(3.3, 3), bm, null, ballG); const r = mulberry(3); for (let i = 0; i < 130; i++) { const y = 1 - 2 * (i + 0.5) / 130, q = Math.sqrt(1 - y * y), a = i * 2.39996; const c = mesh(new THREE.ConeGeometry(0.42, 1.9 + r() * 1.1, 5), i % 3 ? bm : bd, [Math.cos(a) * q * 3.6, y * 3.6, Math.sin(a) * q * 3.6], ballG); c.quaternion.setFromUnitVectors(V3(0, 1, 0), V3(Math.cos(a) * q + (r() - 0.5) * 0.9, y + (r() - 0.5) * 0.9, Math.sin(a) * q + (r() - 0.5) * 0.9).normalize()); } }
const flag = new THREE.Group(); G.add(flag); { mesh(new THREE.CylinderGeometry(0.22, 0.26, 12, 8), woodD, [0, 6, 0], flag); const p = label([['CATVILLE', 112, 0.52, '#ffffff']], 7.6, 3.4, '#e8402f'); p.material.side = THREE.DoubleSide; p.position.set(3.9, 10, 0); flag.add(p); }

// ---------- particles ----------
//@@POOLS
const HORKC = [C('#c9742a'), C('#ffd9a0'), C('#ffffff')], CHIP = [C('#b8743e'), C('#e8c48a'), C('#e0533f')];
const BURSTS = [[T_LAND, [0, 0.5, -50], 120, 34, 22, 0.8, DCOL, 1.3], [T_POUNCE, [0, 0.5, 24], 60, 17, 14, 0.5, DCOL, 1.0], [T_SPL, [165, -8, 9], 200, 22, 30, 0.8, WA, 1.5, 1], [T_HORK, [0, 38, -24], 40, 16, 5, 0.5, HORKC, 0.8], [T_STEVE, [4, 5, 8], 44, 10, 10, 0.4, HORKC, 0.9], [T_FLAT, [0, 1, 6], 160, 46, 26, 0.8, CHIP, 1.5], [T_FLAT, [0, 1, 6], 120, 50, 20, 0.7, DCOL, 1.5]];
const PUFFS = [[T_LAND, [0, 0, -44], 26, 34, 5.5, '#e8d4b0'], [T_POUNCE, [0, 0, 6], 22, 20, 3.4, '#e8d4b0'], [T_FLAT, [0, 0, 0], 34, 52, 7, '#e8d4b0'], [T_FLAT + 0.1, [0, 4, 24], 26, 30, 5, '#f0e2c6'], [T_STEVE, [4, 4, 8], 8, 4, 1, '#ffe2b8']];

// ---------- crowd ----------
const cr = mulberry(7); const CR_ = (a, b) => a + (b - a) * cr();
const TSL = D.trees.map(t => { const [x, z] = P(...t); return [x * U.x + z * U.z, x * A.x + z * A.z]; });
const inField = (s, l, m = 1) => { const p = SL(s, l); const [x0, z0] = P(D.field[0], D.field[1]), [x1, z1] = P(D.field[2], D.field[3]); return p.x > x0 - m && p.x < x1 + m && p.z > z0 - m && p.z < z1 + m; };
const free = (s, l) => HSL.every((h, k) => Math.hypot(s - h[0], l - h[1]) > 8.6) && TSL.every(h => Math.hypot(s - h[0], l - h[1]) > 3.6) && !inField(s, l, 2) && !(Math.abs(s) < 21 && l > 8 && l < 42) && Math.hypot(s + 72, l - 48) > 14;
const CW = [], CROWD = []; for (let i = 0; i < N; i++) if (!SPECIAL.includes(i)) CROWD.push(i);
CROWD.forEach((i, k) => { const c = CW[i] = { k, ph: CR_(0, 9) }; let g = 0; do { c.a = k < 64 ? [CR_(-44, 44), CR_(-28, 50)] : [CR_(-80, 80), CR_(-30, 85)]; g++; } while ((!free(...c.a) || CROWD.slice(0, k).some(j => Math.hypot(CW[j].a[0] - c.a[0], CW[j].a[1] - c.a[1]) < 4)) && g < 500);
  c.b = c.a; for (let j = 0; j < 30; j++) { const b = [c.a[0] + CR_(-14, 14), c.a[1] + CR_(-14, 14)]; let ok = true; for (let q = 1; q <= 6; q++) if (!free(lerp(c.a[0], b[0], q / 6), lerp(c.a[1], b[1], q / 6))) ok = false; if (ok) { c.b = b; break; } }
  c.run = [-26 + (k % 9) * 6.5 + CR_(-1.4, 1.4), -22 + Math.floor(k / 9) * 6 + CR_(-1.5, 1.5), CR_(15, 20)];
  const ra = -0.35 + (k / 44) * (Math.PI + 0.7); c.ring = [SLP[0] - 2 + Math.cos(ra) * (60 + (k % 3) * 4), SLP[1] + 2 + Math.sin(ra) * (31 + (k % 3) * 4)];
  c.edge = [121 + (k % 5) * 5.0 + CR_(-1, 1), 17 + Math.floor(k / 5) * 5 + CR_(-1, 1)];
  let q = 0; do { c.top = [CR_(-22, 30), CR_(-2, 13)]; q++; } while (q < 300 && (CTH.some(h => Math.abs(h[0] - c.top[0]) < 6 && Math.abs(h[1] - c.top[1]) < 5) || CROWD.slice(0, k).some(j => Math.hypot(CW[j].top[0] - c.top[0], CW[j].top[1] - c.top[1]) < 3.6))); });
const base = () => ({ s: 0, l: 0, y: 0, h: FW(Math.PI / 2), w: 0, sp: 0, rx: 0, rz: 0, fk: null, pose: null, bub: null, vis: true, sit: false });
const face0 = (o, s = 0, l = 0) => { o.h = FW(Math.atan2(l - o.l, s - o.s)); };
const walkAt = (c, t) => { const L = Math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]); if (L < 1) return { s: c.a[0], l: c.a[1], h: c.ph, sp: 0 }; const T = L / 3.6, per = 2 * (T + 1.2), q = (t + c.ph * 3) % per, fwd = q < per / 2, k = clamp((fwd ? q : q - per / 2) / T, 0, 1), a = fwd ? c.a : c.b, b = fwd ? c.b : c.a; return { s: lerp(a[0], b[0], k), l: lerp(a[1], b[1], k), h: Math.atan2(b[1] - a[1], b[0] - a[0]), sp: k < 1 ? 3.6 : 0 }; };
function crowd(i, t) {
  const c = CW[i], o = base(), k = c.k, bl = (t + c.ph) % 3.3 < 0.13; [o.s, o.l] = c.a;
  if (t < 12.1) { const q = walkAt(c, t); o.s = q.s; o.l = q.l; o.h = FW(q.h); o.sp = q.sp; o.w = t * 6.5; return o; }
  if (t < 17.3) { if (t < T_LAND) { face0(o, 0, -62); o.look = 1; o.fk = 'blank'; } else { const x = t - T_LAND; o.y = Math.max(0, Math.sin(x * 9)) * 3.2 * Math.exp(-x * 4); if (x > 0.5) { face0(o, 0, -62); o.look = 0.8; } o.fk = 'scared'; if (k % 3 === 0) o.pose = 'panic'; } return o; }
  if (t < 19.1 && k < 63) { const x = t - 17.3; o.s = c.run[0] * (1 + x * 0.12) + Math.sin(t * 5 + c.ph) * 0.8; o.l = c.run[1] + x * c.run[2]; o.h = FW(Math.PI / 2 + Math.sin(t * 5 + c.ph) * 0.2); o.sp = 14; o.w = t * 19 + c.ph; o.pose = k % 4 ? 'panic' : null; o.fk = 'scared'; return o; }
  if (t < 25.4) { const a = t * 2.6 * (k % 2 ? 1 : -1) + c.ph; o.s += Math.cos(a) * 2.2; o.l += Math.sin(a) * 2.2; o.h = FW(a + (k % 2 ? 1 : -1) * Math.PI / 2); o.sp = 10; o.w = t * 17 + c.ph; o.pose = k % 3 ? 'panic' : null; o.fk = 'scared'; if (Math.abs(c.a[0]) < 20 && c.a[1] > -44 && t > 22.19) o.vis = false; return o; }
  if (t >= 28.3 && t < 35.6) { if (k < 18) { [o.s, o.l] = c.edge; if (k % 5 === 4) o.s -= 2; face0(o, 150, 0); o.fk = t < 33.2 ? (bl ? 'blink' : 'blank') : 'scared'; if (t > 33.3) { o.look = -0.5; if (k % 2) o.pose = 'panic'; } } return o; }
  if (t < T_FLOP) { face0(o, 0, -46); o.look = t > 51.3 ? 0.9 : 0.5; o.fk = bl ? 'blink' : t > 53 ? 'scared' : k % 3 ? 'blank' : 'calm'; if (t >= 42.4 && t < 45.4 && Math.hypot(c.a[0] - 4, c.a[1] - 8) < 11) o.vis = false; if (t >= 45.4 && t < 51.3 && Math.hypot(c.a[0], c.a[1] - 3) < 15) o.vis = false; if (t >= 48.5 && t < 51.3) { o.s += Math.sin(t * 60 + k) * 0.12; o.y = Math.abs(Math.sin(t * 13 + k)) * 0.5; o.fk = 'happy'; o.look = 0; } if (Math.abs(o.s) < 22 && o.l < 0 && t < 51.3) o.vis = false; return o; }
  if (t < 55.9) { const x = t - T_FLOP; o.s = c.run[0] * (1 + x * 0.5); o.l = c.run[1] + 8 + x * 22; o.sp = 14; o.w = t * 19 + c.ph; o.pose = 'panic'; o.fk = 'scared'; if (k > 50) o.vis = false; return o; }
  if (k < 44 && t < 58.4) { [o.s, o.l] = c.ring; face0(o, 0, SLP[1]); o.fk = bl ? 'blink' : 'blank'; o.look = 0.3; if (k % 6 === 0) { o.bub = '?'; o.bt = t - 56.4 - k * 0.02; } return o; }
  if (k < 16) { const tt = 58.75 + k * 0.1; [o.s, o.l] = c.top; const x = t - tt; o.y = catTop(o.s, o.l, t) - 0.25 + (x < 0.4 ? 9 * Math.max(0, 0.4 - x) / 0.4 : 0); o.vis = x > 0; o.h = FW(Math.PI / 2 + Math.sin(c.ph) * 0.9); o.fk = bl ? 'blink' : k % 3 ? 'happy' : 'calm'; if (t < 62.4) { o.pose = k % 2 ? 'cheer' : 'hammer'; } else if (k % 4 === 0) { o.pose = 'cheer'; o.y += Math.abs(Math.sin(t * 5 + k)) * 1.3; } else if (k % 4 === 1) { o.pose = 'wave'; } return o; }
  if (k < 44) { [o.s, o.l] = c.ring; face0(o, 0, SLP[1]); o.fk = bl ? 'blink' : 'happy'; if (k % 3 === 0) o.pose = 'wave'; return o; }
  o.vis = Math.hypot(o.s, o.l * 1.3) > 62; return o;
}
// ---------- heroes ----------
const TB = [3.6, 24.5];    // Bob's table
function bob(t) {
  const o = base(), bl = t % 2.7 < 0.12; o.s = 0; o.l = 23; o.h = FW(1.1); o.fk = bl ? 'blink' : 'calm';
  if (t < 10) { o.sit = true; o.y = 0.9; o.h = FW(0.75); o.pose = 'hold1'; o.fk = bl ? 'blink' : t < 7.1 ? 'happy' : 'star'; if (t > 7.1 && t < 8.4) { o.fk = 'sleep'; o.mth = 1; } if (t > T_SNATCH - 0.05) { o.fk = t < 9.35 ? 'scared' : 'angry'; o.pose = null; } if (t < 5) o.fk = 'happy'; return o; }
  if (t < 12.1) { o.l = 24; o.h = FW(Math.PI / 2 - 0.12); o.look = 0.75 * ss(10.3, 10.8, t); o.fk = bl ? 'blink' : t < 11 ? 'angry' : 'sad'; o.pose = 'signup'; return o; }
  if (t < 17.3) { o.l = 27; o.s = -1; o.h = FW(Math.PI / 2); o.pose = 'signup'; const x = t - T_LAND; if (x > 0) o.y = Math.max(0, Math.sin(x * 10)) * 3 * Math.exp(-x * 4); o.fk = t < T_LAND ? (t > 13 ? 'star' : 'happy') : t < 15.1 ? 'scared' : bl ? 'blink' : 'blank'; if (t < T_LAND) o.look = 1; return o; }
  if (t < 19.1) { const x = t - 17.3; o.s = -2; o.l = 12 + x * 15; o.sp = 14; o.w = t * 19; o.pose = 'panic'; o.fk = 'scared'; return o; }
  if (t < 28.3) { o.s = -15; o.l = 26; o.fk = 'scared'; if (t > 25.4) { o.s = -9.5; o.l = 14; o.h = FW(0.15); o.pose = 'panic'; o.fk = t < 26.6 ? 'scared' : 'blank'; if (t > 26.6) o.pose = null; } if (t < 25.4 && t > 22) o.vis = false; return o; }
  if (t < 35.6) { o.s = 130; o.l = 13; face0(o, 150, 0); o.fk = 'blank'; return o; }
  if (t < 45.4) { o.s = -8; o.l = 10; o.fk = bl ? 'blink' : 'blank'; if (t < 42.4) { o.s = -16; face0(o, 0, -46); } else { face0(o, 4, 8); if (t > T_STEVE) o.fk = 'scared'; } return o; }
  if (t < 51.3) { o.s = 6.5; o.l = 0.5; o.h = FW(Math.PI + 0.55); o.pose = 'rake'; o.look = 0.9; o.fk = t < 46.6 ? 'strain' : bl ? 'blink' : 'happy'; if (t > 48.5) { o.fk = 'laugh'; o.s += Math.sin(t * 66) * 0.12; } return o; }
  if (t < T_FLOP) { o.s = -4; o.l = 22; o.h = FW(-Math.PI / 2 + 0.6); o.look = 1; o.fk = 'scared'; return o; }
  if (t < 55.9) { o.vis = false; return o; }
  if (t < 65.1) { o.s = -10; o.l = 44; o.h = FW(-1.2); o.fk = bl ? 'blink' : 'blank'; if (t > 58.4) { o.h = FW(Math.PI / 2); o.fk = 'happy'; o.pose = 'cheer'; } return o; }
  o.s = HTOP[0] - 1.6; o.l = HTOP[2] - 0.5; o.y = HTOP[1] + 0.5; o.sit = true; o.h = FW(0.9); o.fk = bl ? 'blink' : 'star'; o.pose = 'hold1'; if (t > 66.6 && t < T_SN2) { o.fk = 'sleep'; o.mth = 1; } if (t > T_SN2 - 0.04) { o.pose = null; o.fk = t < 68.5 ? 'scared' : bl ? 'blink' : 'blank'; } if (t > 69.6) { o.h = FW(Math.PI / 2 - 0.1); o.fk = t < T_WAKE + 0.5 ? 'angry' : 'scared'; if (t > T_WAKE + 0.7) o.pose = 'panic'; } return o;
}
const FLY = t => { const a = t - T_FLING; return [22 - a * 16, 34 + a * 62 - a * a * 8, -4 - a * 60]; };
function tim(t) {
  const o = base(), bl = (t + 1.3) % 2.7 < 0.12; o.s = -8.5; o.l = 25; o.h = FW(0.5); o.fk = bl ? 'blink' : 'calm';
  if (t < 10) { if (t > 5 && t < 7) { o.pose = 'wave'; o.fk = 'happy'; } if (t > T_SNATCH) { o.fk = 'laugh'; o.pose = 'belly'; } return o; }
  if (t < 12.1) { o.s = -7.5; o.l = 22; o.h = FW(1.0); o.look = 0.6; o.fk = 'happy'; return o; }
  if (t < 17.3) { o.s = 8; o.l = 22; o.h = FW(Math.PI / 2 + 0.2); o.fk = t < T_LAND ? 'star' : 'scared'; if (t < T_LAND) o.look = 1; else { const x = t - T_LAND; o.y = Math.max(0, Math.sin(x * 10)) * 3.6 * Math.exp(-x * 4); o.pose = 'panic'; } return o; }
  if (t < 19.1) { const x = t - 17.3; o.s = 6; o.l = 4 + x * 15.5; o.sp = 14; o.w = t * 19 + 2; o.pose = 'panic'; o.fk = 'scared'; const tr = t - 18.2; if (tr > 0) { o.rx = Math.min(1.45, tr * 6); o.l = 4 + 0.9 * 15.5 + (1 - Math.exp(-tr * 5)) * 4; o.sp = 0; o.y = 0; o.fk = 'swirl'; } return o; }
  if (t < T_LEAP + 0.05 && t > 22.2) { o.s = 0; o.l = 27; o.h = FW(Math.PI / 2); o.fk = t < 22.9 ? (bl ? 'blink' : 'calm') : t < 23.5 ? 'blank' : 'scared'; o.s += t > 23.5 ? Math.sin(t * 60) * 0.1 : 0; return o; }
  if (t < 25.4) { o.s = 0; o.l = 27; o.h = FW(Math.PI / 2); o.fk = 'scared'; o.pose = 'panic'; if (t >= T_POUNCE) o.vis = false; if (t < 22) o.s = 12; return o; }
  if (t < 28.3) { o.s = 4; o.l = 10.4; o.y = -1.6; o.h = FW(Math.PI / 2); o.pose = t > 26.9 ? 'wave' : 'flat'; o.fk = t < 26.2 ? 'swirl' : bl ? 'blink' : t < 26.9 ? 'blank' : 'happy'; return o; }
  if (t < 35.6) { o.s = 125; o.l = 9; face0(o, 150, 0); o.fk = 'blank'; return o; }
  if (t < T_FLING) { const p = tailTip(t); o.s = p[0]; o.y = p[1] + 2.0; o.l = p[2] + 1.5; o.h = FW(Math.PI / 2); o.rz = -Math.cos((t - 35.6) * 4.6) * 0.5; o.pose = t < 36.9 ? 'cheer' : 'panic'; o.fk = t < 36.9 ? 'star' : 'scared'; o.kick = 1; return o; }
  if (t < 40.1) { const p = FLY(t); [o.s, o.y, o.l] = p; o.rx = t * 9; o.rz = t * 3; o.h = FW(1); o.pose = 'panic'; o.fk = 'scared'; if (t > 39.35) o.vis = false; return o; }
  if (t < 45.4) { o.vis = false; return o; }
  if (t < 51.3) { o.s = -11; o.l = 4; o.h = FW(0.4); o.fk = t < 48.5 ? (bl ? 'blink' : 'calm') : 'laugh'; if (t > 48.5) { o.s += Math.sin(t * 62) * 0.12; o.pose = 'cheer'; } return o; }
  if (t < T_FLOP) { o.s = 6; o.l = 25; o.h = FW(Math.PI / 2); o.fk = t < 53 ? 'happy' : 'blank'; o.pose = t < 53 ? 'wave' : null; return o; }
  if (t < 58.4) { o.s = 14; o.l = 42; face0(o, 0, 0); o.fk = 'blank'; if (t < 55.9) o.vis = false; return o; }
  o.s = 22; o.l = 5; o.y = catTop(22, 5, t) - 0.2; o.h = FW(Math.PI / 2); o.pose = 'cheer'; o.fk = 'star'; o.y += Math.abs(Math.sin(t * 6)) * 2.4; return o;
}
function mike(t) { const o = base(), bl = t % 3 < 0.12; if (t < 28.3) { o.s = 141; o.l = 15; return o; }
  if (t < 35.6) { o.s = 141.5; o.l = 12.5; face0(o, 148, 0); o.h = FW(-0.5); o.fk = t < 29.6 ? 'happy' : t < 31.2 ? 'blank' : 'scared'; if (t < 29.6) o.pose = 'wave'; else if (t > 31.2 && t < 34) o.pose = 'panic'; if (t > 33.3) { o.h = FW(0.25); o.look = -0.6; } if (t > 34.5) { o.fk = bl ? 'blink' : 'sad'; o.h = FW(0.9); } return o; }
  if (t >= 58.4) { o.s = -16; o.l = 9; o.y = catTop(-16, 9, t) - 0.2; o.h = FW(Math.PI / 2 + 0.2); o.pose = t < 62.4 ? 'hammer' : 'wave'; o.fk = bl ? 'blink' : 'happy'; return o; } o.vis = false; return o; }
const ballAt = t => { if (t < T_HORK || t >= 45.4) return null; const x = t - T_HORK, T = 0.65; const p0 = [0, 36, -24], p1 = [4, 4, 8]; if (x < T) { const k = x / T; return [lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k) + 10 * Math.sin(k * Math.PI), lerp(p0[2], p1[2], k), x * 9]; } const b = x - T; return [4, 4 + 3.2 * Math.abs(Math.sin(b * 7)) * Math.exp(-b * 4) + (t < T_STEVE && t > 43.3 ? 0.25 * Math.sin(t * 45) : 0), 8, T * 9 * 0]; };
function steve(t) { const o = base(); const b = ballAt(t); if (t < 22) { o.s = 18; o.l = 20; return o; } if (b && t > T_STEVE) { const x = t - T_STEVE; o.s = b[0]; o.l = b[2] + 0.3; o.y = lerp(0, 3.9, backOut(x / 0.3)); o.h = FW(Math.PI / 2); o.fk = x < 0.35 ? 'swirl' : (t % 1.1 < 0.12 ? 'blink' : 'blank'); if (x > 0.75) o.pose = 'wave'; return o; } if (t >= 58.4) { o.s = 30; o.l = 4; o.y = catTop(30, 4, t) - 0.2; o.fk = 'happy'; return o; } o.vis = false; return o; }
function state(i, t) { return i === BOBI ? bob(t) : i === TIMI ? tim(t) : i === MIKEI ? mike(t) : i === STEVEI ? steve(t) : crowd(i, t); }
function cheeseAt(t) { if (t < T_SNATCH) return [TB[0], 2.42 + (t > 7.1 ? 0 : 0), TB[1], 2.6, 1]; if (t < 10) { const m = mouseAt(t); return [m.s + Math.cos(m.h) * 1.2, m.y + 3.0, m.l + Math.sin(m.h) * 1.2, 1, 0.95]; } if (t >= 65.1 && t < T_SN2) return [HTOP[0] + 2.2, HTOP[1] + 2.5, HTOP[2] + 1.6, 2.6, 1]; if (t >= T_SN2) { const m = mouseAt(t); return t < 69.6 ? [m.s + Math.cos(m.h) * 1.2, m.y + 3.0, m.l + Math.sin(m.h) * 1.2, 1, 0.95] : [m.s + 0.2, m.y + 1.0, m.l + 1.5, 2.2, 0.7]; } return null; }
const headPt = (p) => V3(...p).applyEuler(new THREE.Euler(0, 1.12, 0, 'YXZ')).add(V3(...PO.sleep.H)).applyEuler(new THREE.Euler(0, -Math.PI / 2, 0)).add(V3(SLP[0], 0, SLP[1]));   // point on the sleeping head -> (s,y,l)
function mouseAt(t) {
  const hop = r => Math.abs(Math.sin(t * r)) * 0.5;
  if (t > 7.1 && t < 10) { if (t < 8.7) { const k = ss(7.3, 8.6, t); return { s: lerp(13, 6.8, k), l: lerp(21.5, 24, k), y: hop(9) * (k < 1 ? 1 : 0), h: 2.8, run: k < 1 }; } if (t < T_SNATCH) { const k = (t - 8.7) / 0.3; return { s: lerp(6.8, 5.2, k), l: 24.2, y: 2.4 * Math.sin(k * Math.PI * 0.6), h: Math.PI }; } const k = t - T_SNATCH; return { s: 5.2 + k * 11, l: 24.2 + k * 3, y: Math.max(0, 2 - k * 8) + hop(17), h: 0.25, run: 1 }; }
  if (t >= 67.7 && t < 69.6) { const a = [HTOP[0] + 10, HTOP[1] - 3.2], b = [HTOP[0] + 4, HTOP[1] + 2]; if (t < T_SN2) { const k = ss(67.75, T_SN2, t); return { s: lerp(a[0], b[0], k), y: lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * 2, l: HTOP[2] + 1.8, h: Math.PI }; } const x = t - T_SN2, k = ss(0, 0.5, x); return { s: lerp(b[0], HTOP[0] + 7.4, k), y: lerp(b[1], HTOP[1] - 2.2, k) + hop(13), l: HTOP[2] + lerp(1.8, 6.5, k), h: x < 0.55 ? 0.3 : 1.35, run: x < 0.5 }; }
  if (t >= 69.6) { const p = headPt([0, -1.4, 15.8]); return { s: p.x, y: p.y, l: p.z, h: Math.PI / 2 + (t > T_WAKE + 0.95 ? -2.0 * ss(T_WAKE + 0.95, T_WAKE + 1.1, t) * 0 : 0) + 0.25, eat: t < T_WAKE + 0.95, fr: t > T_WAKE + 0.95 }; }
  return null;
}
function sheepAt(j, t) { const SHP = [[-16, 34], [22, 24], [-24, 22], [17, 44], [-19, 48], [26, 48], [-66, 22], [64, 34], [-60, 2], [70, 8], [12, 60], [-12, 62]]; const [s, l] = SHP[j]; const o = { s, l, y: 0, h: HR[j + 5] * 6, rx: 0, rz: 0, vis: true, chew: 1 };
  if (t >= 14.6 && t < 55.9) { o.chew = 0; o.h = Math.atan2(-60 - l, -s); if (t > 17.3 && t < 25) { o.y = Math.abs(Math.sin(t * 9 + j)) * 1.5; o.leg = 1; } }
  if (t >= 55.9) { if (j < 5) { if (t < 59.9 + j * 0.2) { o.vis = false; return o; } const p = [[-25, 2], [-6, 14], [18, 14], [34, -3], [8, 15]][j]; o.s = p[0]; o.l = p[1]; o.y = catTop(o.s, o.l, t) - 0.3; o.h = 1.2 + j; } else if (Math.hypot(o.s, o.l) < 46) o.vis = false; } return o; }
// ---------- houses: houses[CTI[j]] move onto the cat ----------
const CTI = [0, 1, 2, 3, 6, 7];
function houseAt(k, t) {
  const [s, l] = HSL[k], o = { s, l, y: 0, ry: null, rx: 0, rz: 0, sq: 1, vis: true, sc: 1 };
  if (k === MH) { o.ry = 0.42; const p = PUSH(t); o.s = s + EN[0] * p; o.l = l + EN[1] * p; if (t > 31.9 && t < T_FALLH) o.rz = -0.05 * ss(32.75, 33.2, t) + (t % 0.1) * 0.05; const x = t - T_FALLH; if (x > 0) { const f = Math.min(x, T_SPL - T_FALLH); o.s += EN[0] * 9 * f; o.l += EN[1] * 9 * f; o.y = -17 * f * f - 1; o.rz = -0.75 * f * f; if (t > T_SPL) { const q = t - T_SPL; o.y = -13 + 2.6 * Math.sin(q * 5) * Math.exp(-q * 1.2); o.rz = -0.75 + 0.1 * Math.sin(q * 4); } } if (t > 35.6) o.vis = false; return o; }
  if (t >= 48.5 && t < 51.3) { o.rz = Math.sin(t * 58 + k) * 0.014; o.y = Math.abs(Math.sin(t * 40 + k)) * 0.12; }
  if (t >= T_LAND && t < 15.3) { const x = t - T_LAND; o.y = Math.max(0, Math.sin(x * 11)) * 2.2 * Math.exp(-x * 5); }
  const j = CTI.indexOf(k); if (t >= 55.9) { if (j >= 0) { const h = CTH[j], x = t - h[2]; if (x < 0) { o.vis = false; return o; } o.s = h[0]; o.l = h[1]; o.y = catTop(h[0], h[1] + 2, t) - 1.6; o.ry = h[3]; o.sc = 0.78 * backOut(x / 0.35); o.sq = 1 - 0.25 * Math.exp(-x * 6) * Math.cos(x * 20); o.rz = h[4]; } else if (k === 5 || Math.hypot((s - SLP[0]) / 58, (l - SLP[1]) / 27) < 1) o.vis = false; }
  return o;
}
//@@TEXT

// ---------- shots ----------
let FOCUS = V3(0, 0, 0), shakeAmt = 0;
const cam = (pos, look, fov = 38) => { if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); } camera.position.copy(pos); camera.lookAt(look); FOCUS.copy(look); };
const SHOTS = [1.75, 3.3, 4.0, 5.0, 7.1, 8.85, 10.0, 12.1, 14.3, 17.3, 19.1, 22.2, 24.7, 25.4, 28.3, 31.2, 33.25, 35.6, 37.9, 40.1, 42.4, 45.4, 48.5, 51.3, 54.5, 55.9, 58.4, 62.4, 65.1, 67.7, 69.6];
const shotN = t => { const i = SHOTS.findIndex(x => t < x); return i < 0 ? SHOTS.length : i; };
function shot(t, st) {
  const n = shotN(t), a = n ? SHOTS[n - 1] : 0, b = SHOTS[n] ?? TOTAL, k = (t - a) / (b - a);
  switch (n) {
    case 0: return cam(SL(lerp(2, 1, k), lerp(58, 50, k), 6), SL(0, -20, lerp(17, 18, k)), 46);
    case 1: return cam(SL(4, 66, 5), SL(0, 6, 27), 62);
    case 3: return cam(SL(lerp(-46, -36, k), lerp(170, 140, k), lerp(110, 84, k)), SL(0, 6, 0));
    case 4: return cam(SL(lerp(-1, -2, k), lerp(74, 69, k), 12), SL(-2.2, 24, 6));
    case 5: return cam(SL(5, lerp(66, 61, k), 9), SL(4.2, 24, 5.6), 36);
    case 6: return cam(SL(lerp(5, 7, k), 64, 10), SL(lerp(4, 7, k), 24, 5.8), 40);
    case 7: return cam(SL(-2.5, lerp(72, 67, k), 11), SL(-2.6, 24, 8.4), 38);
    case 8: return cam(SL(0, 100, lerp(96, 90, k)), SL(0, -60, lerp(120, 112, k)), 46);
    case 9: return cam(SL(lerp(3, 1, k), lerp(74, 68, k), 8), SL(-0.5, -20, lerp(29, 27, k)), 52);
    case 10: return cam(SL(0, lerp(92, 96, k), 26), SL(0, -10, 27), 56);
    case 11: { const e = ss(0.5, 0.85, k); return cam(SL(0, lerp(42, 34, k), lerp(54, 32, e)), SL(0, -50, lerp(47, 21, e)), 38); }
    case 12: return cam(SL(lerp(5, 3, k), lerp(64, 60, k), 7), SL(0, -20, 17), 44);
    case 13: return cam(SL(6, 80, 7), SL(0, 0, 27), 58);
    case 14: return cam(SL(lerp(5, 4.5, k), lerp(43, 37, k), 9), SL(1.6, 4, 5.4), 40);
    case 15: return cam(SL(lerp(133, 135, k), lerp(172, 162, k), 40), SL(132, 0, 36), 42);
    case 16: return cam(SL(lerp(138, 134, k), lerp(150, 138, k), 30), SL(131, 0, 38), 42);
    case 17: return cam(SL(172, 122, 34), SL(147, 0, lerp(26, 20, ss(0.1, 0.5, k))), 50);
    case 18: return cam(SL(lerp(4, 2, k), 74, 24), SL(0, -20, 30), 50);
    case 19: { const p = FLY(Math.min(t, T_FLING + 1.5)); return cam(SL(4, 74, 24), SL(lerp(2, p[0] * 0.6, ss(0, 0.5, k)), -60, lerp(34, 92, ss(0, 0.5, k))), 50); }
    case 20: return cam(SL(lerp(4, 2, k), lerp(44, 36, k), 48), SL(0, -44, 45), 40);
    case 21: return cam(SL(lerp(4, 3, k), lerp(70, 58, ss(0.3, 0.5, k)), 12), SL(0.5, 4, 9.5), 40);
    case 22: return cam(SL(lerp(12, 9, k), lerp(78, 74, k), 17), SL(0, -10, 21), 48);
    case 23: return cam(SL(0, lerp(72, 64, k), 20), SL(0, -14, 24), 48);
    case 24: return cam(SL(lerp(3, 2, k), lerp(76, 72, k), 8), SL(0, -20, 34), 54);
    case 25: return cam(SL(0, 138, 52), SL(0, -10, 24), 44);
    case 26: return cam(SL(lerp(-18, -12, k), lerp(218, 232, k), lerp(96, 106, k)), SL(-7, 0, 14), 46);
    case 27: return cam(SL(lerp(34, 10, k), lerp(150, 138, k), 74), SL(lerp(6, 2, k), 0, 27), 42);
    case 28: return cam(SL(lerp(40, 22, k), lerp(76, 72, k), 50), SL(lerp(10, 4, k), 2, 30), 42);
    case 29: return cam(SL(HTOP[0] + 5, HTOP[2] + lerp(33, 29, k), HTOP[1] + 8), SL(HTOP[0] + 0.8, HTOP[2], HTOP[1] + 3.4), 38);
    case 30: return cam(SL(HTOP[0] + 5, HTOP[2] + 42, HTOP[1] + 9), SL(HTOP[0] + 3.4, HTOP[2], HTOP[1] + 2.6), 38);
    default: { const e = ss(0.28, 0.45, k); return cam(SL(HTOP[0] - 24, HTOP[2] + lerp(88, 76, e), 24), SL(HTOP[0] - 1, HTOP[2], 23), 44); }
  }
}
// ---------- overlay ----------
const W_ = '#ffffff', Y_ = '#ffd84a', O_ = '#ff9a4a', R_ = '#ff5a3a', B_ = '#7fc8ff', G_ = '#8ff05a', K_ = '#ff9ab8';
const CAP = [
  [0.1, 1.25, [['I gave a tiny village', W_, 84]]], [1.25, 3.2, [['ONE GIANT', W_, 104], ['CAT', O_, 160]]],
  [4.25, 5.2, [['So this is', W_, 80], ['BOB.', Y_, 120]]], [5.25, 7.0, [['He just wants to', W_, 80], ['eat his CHEESE', Y_, 108]]],
  [7.35, 8.8, [['But this MOUSE', K_, 98], ['steals it.', W_, 96]]], [8.9, 9.95, [['Every single', W_, 84], ['DAY.', R_, 130]]],
  [10.35, 12.0, [['So Bob asked me', W_, 80], ['for a CAT', O_, 124]]], [12.55, 14.2, [['And look...', W_, 80], ["I've got a CAT", O_, 110]]],
  [15.25, 17.2, [["I might've gotten", W_, 80], ['the SIZE wrong', O_, 108]]], [17.5, 19.0, [['EVERYBODY', W_, 108], ['RAN!', R_, 144]]],
  [19.35, 20.8, [['Which is the', W_, 80], ['WORST thing', R_, 116]]], [20.8, 22.15, [['you can do in front', W_, 78], ['of a CAT', O_, 120]]],
  [22.45, 23.25, [['Oh no.', W_, 116]]], [23.25, 24.65, [["She's doing", W_, 84], ['the WIGGLE', Y_, 120]]],
  [26.15, 26.9, [["Tim's FINE.", B_, 118]]], [26.9, 28.2, [["He's between", W_, 84], ['the TOES', K_, 126]]],
  [28.55, 31.1, [["Then she found MIKE'S HOUSE", W_, 60], ['right on the EDGE', O_, 100]]], [31.65, 33.1, [["DON'T", R_, 124], ['do it.', W_, 104]]], [34.45, 35.5, [['She', W_, 88], ['DID IT.', R_, 138]]],
  [35.85, 37.75, [['So Tim tried to', B_, 82], ['RIDE THE TAIL', W_, 112]]], [38.55, 40.0, [['The tail said', W_, 84], ['NO.', R_, 150]]],
  [40.35, 42.2, [['Then she coughed up', W_, 76], ['a HAIRBALL', O_, 120]]], [42.95, 44.1, [["Wait. That's not", W_, 84], ['a hairball.', W_, 92]]], [44.1, 45.3, [["That's", W_, 84], ['STEVE.', G_, 142]]],
  [45.65, 46.95, [['So Bob grabbed', W_, 82], ['a RAKE', Y_, 126]]], [46.95, 48.4, [['and SCRATCHED', W_, 92], ['her CHIN', K_, 120]]], [48.75, 50.9, [['And she', W_, 84], ['LOVED it!', K_, 134]]],
  [51.55, 53.0, [['But then she', W_, 80], ['got SLEEPY', B_, 118]]], [53.0, 54.45, [['right over', W_, 84], ['the TOWN.', R_, 122]]], [56.55, 58.3, [['And that', W_, 84], ['WAS the town.', R_, 106]]],
  [58.65, 60.1, [['Nobody could', W_, 82], ['MOVE her.', O_, 118]]], [60.1, 62.3, [['So they built a', W_, 80], ['NEW ONE on top', Y_, 106]]],
  [62.65, 63.95, [["It's warm,", O_, 92], ["it's fluffy,", W_, 92]]], [63.95, 65.0, [['and the floor', W_, 82], ['PURRS.', K_, 130]]],
  [65.35, 67.6, [['And Bob finally got', W_, 76], ['to eat his CHEESE', Y_, 96]]], [68.5, 69.55, [['Nope.', W_, 140]]], [70.65, 72.6, [['Oh. She\'s', W_, 88], ['AWAKE.', R_, 138]]],
];
function nameTag(name, i, st, t, t0, col = '#ffd84a', hh = 7.4) {
  const q = state(i, st); const p = SL(q.s, q.l, q.y + hh).project(camera); if (p.z > 1) return; const x = (p.x + 1) / 2 * SW, y = (1 - p.y) / 2 * SH;
  octx.save(); octx.translate(x, y - 30); const sc = backOut((t - t0) / 0.25) * 0.85; octx.scale(sc, sc); octx.fillStyle = col; octx.strokeStyle = '#22161e'; octx.lineWidth = 6; const w = name.length > 4 ? 115 : 95; octx.beginPath(); octx.roundRect(-w, -34, 2 * w, 68, 34); octx.fill(); octx.stroke();
  octx.beginPath(); octx.moveTo(-14, 32); octx.lineTo(0, 54); octx.lineTo(14, 32); octx.fill(); octx.stroke(); octx.fillRect(-16, 26, 32, 9); txt(name, 0, 2, 48, '#2a1e1e', 1, 0.1); octx.restore();
}
function drawOverlay(t) {
  const st = simTime(t);
  if (t >= COLD && t < CARD) { octx.fillStyle = '#000'; octx.fillRect(0, 0, SW, SH); const k = backOut((t - COLD) / 0.2); octx.save(); octx.translate(SW / 2, SH / 2); octx.scale(k, k); txt('3 HOURS EARLIER...', 0, 0, 84, '#ffffff', 1, 10); octx.restore(); return; }
  const g = octx.createRadialGradient(SW / 2, SH / 2, SH * 0.35, SW / 2, SH / 2, SH * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.22)'); octx.fillStyle = g; octx.fillRect(0, 0, SW, SH);
  if (t > 5.1 && t < 7.1) { nameTag('BOB', BOBI, st, t, 5.1, '#ffd84a', 7.2); if (t > 5.5) nameTag('TIM', TIMI, st, t, 5.5, '#7fc8ff'); }
  if (t > 28.6 && t < 31.2) nameTag('MIKE', MIKEI, st, t, 28.6, '#ff9ab8', 7); if (t > 44.1 && t < 45.4) nameTag('STEVE', STEVEI, st, t, 44.1, '#8ff0a0', 7.2);
  for (const [t0, t1, lines] of CAP) { if (t < t0 || t >= t1) continue; lines.forEach(([s, col, size], j) => { const k = (t - t0 - j * 0.12) / 0.25; if (k <= 0) return; const o = t > t1 - 0.12 ? Math.max(0, (t1 - t) / 0.12) : 1; octx.save(); octx.translate(SW / 2, [320, 410][j]); const sc = backOut(k) * o; octx.scale(sc, sc); shadowTxt(s, 0, 0, Math.round(size * 0.8), col); octx.restore(); }); }
  const fl = t > 3.1 && t < COLD ? (t - 3.1) / 0.2 : 0; if (fl > 0) { octx.fillStyle = `rgba(255,250,240,${fl})`; octx.fillRect(0, 0, SW, SH); }
  if (t > 39.35 && t < 39.95) { const x = t - 39.35, r = 120 * Math.sin(x / 0.6 * Math.PI); const p = V3(...FLY(39.35)), q = SL(p.x, p.z, p.y).project(camera); octx.save(); octx.translate((q.x + 1) / 2 * SW, (1 - q.y) / 2 * SH); octx.rotate(x * 2); octx.fillStyle = '#fff'; octx.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, d = i % 2 ? r * 0.16 : r; octx.lineTo(Math.cos(a) * d, Math.sin(a) * d); } octx.closePath(); octx.fill(); octx.restore(); }
}

// ---------- update ----------
let HV = null; const _o = new THREE.Object3D(), PIV = V3(0, 2.4, 0);
function update(t, vt) {
  shakeAmt = 0; const quake = (t0, amp, dur) => { const a = t - t0; if (a >= 0 && a < dur) shakeAmt = Math.max(shakeAmt, amp * (1 - a / dur)); };
  quake(T_LAND, 2.4, 0.9); quake(T_POUNCE, 1.6, 0.6); quake(T_SPL, 0.8, 0.5); quake(T_HORK, 0.6, 0.3); quake(T_FLAT, 2.8, 0.9); for (const h of CTH) quake(h[2], 0.4, 0.15); if (t > 48.5 && t < 51.3) shakeAmt = 0.16;
  const n = shotN(vt); scene.background.copy(C('#8fd3ff')); scene.fog.color.copy(scene.background); sun.intensity = 2.4; hemi.intensity = 1.6;
  setCat(cat(t), t); CAT.updateMatrixWorld(true);
  houses.forEach((h, k) => { const q = houseAt(k, t); h.vis = q.vis; h.outer.visible = q.vis; h.outer.rotation.order = 'YXZ'; h.outer.position.copy(SL(q.s, q.l, q.y)); if (h.ry0 === undefined) h.ry0 = h.outer.rotation.y; h.outer.rotation.set(q.rx, q.ry === null ? h.ry0 : YAW + q.ry, q.rz); h.outer.scale.set(q.sc / Math.sqrt(q.sq), q.sc * q.sq, q.sc / Math.sqrt(q.sq)); h.q = q; h.boards.visible = h.eyes.visible = false; h.smoke.forEach((sm, j) => { const ph = (t * 0.45 + j / 3 + k * 0.17) % 1; sm.visible = k % 2 === 0 && !(k === MH && t > T_FALLH); sm.position.set(h.chimney.x + Math.sin(ph * 6 + k) * 0.6, h.chimney.y + 1.8 + ph * 5, h.chimney.z); sm.scale.setScalar(0.6 + ph * 1.2); sm.material.opacity = 0.6 * (1 - ph); }); });
  // props
  const top = t >= 65.1; table.visible = t < 10 || (top && t < 69.6); if (top) table.position.set(HTOP[0] + 2.2, HTOP[1], HTOP[2] + 1.6); else table.position.set(TB[0], 0, TB[1]);
  const ch = cheeseAt(t); cheese.visible = !!ch; if (ch) { cheese.position.set(ch[0], ch[1], ch[2]); cheese.rotation.y = ch[3]; cheese.scale.setScalar(ch[4]); }
  const mo = mouseAt(t); mouse.visible = !!mo; if (mo) { mouse.position.set(mo.s, mo.y, mo.l); mouse.rotation.set(0, Math.PI / 2 - mo.h, mo.eat ? Math.sin(t * 22) * 0.05 : mo.fr ? Math.sin(t * 60) * 0.05 : 0); mouse.scale.setScalar(t > 69.6 ? 1.3 : 1.25); mFeet.forEach((f, j) => f.position.z = 0.4 + (mo.run ? Math.sin(t * 30 + j * Math.PI) * 0.5 : 0)); mTail.rotation.z = Math.sin(t * 6) * 0.2; }
  const bo = bob(t); sign.visible = t >= 10 && t < 17.3; if (sign.visible) { const down = t > 15.2 ? 1 : 0; sign.position.set(bo.s + 0.2, bo.y + 3.4 - down * 2.9, bo.l + 1.1); sign.rotation.set(0, 0.04, t < 12.1 ? Math.sin(t * 8) * 0.07 : down ? 0.04 : 0.05); if (down) sign.position.s = 0; if (t > 15.2) { sign.position.x = bo.s - 4.6; sign.position.z = bo.l; sign.position.y = 0; } }
  rake.visible = t >= 45.4 && t < 51.3; if (rake.visible) { const q = Math.sin(t * 15) * 0.9; rake.position.set(bo.s - 0.6, bo.y + 1.2 + q * 0.4, bo.l - 0.9); rake.rotation.set(-0.62, 0, 0.42 + q * 0.05); }
  const ba = ballAt(t); ballG.visible = !!ba; if (ba) { ballG.position.set(ba[0], ba[1], ba[2]); ballG.rotation.set(ba[3], 0, 0); }
  flag.visible = t >= 61.5; if (flag.visible) { flag.position.set(9, catTop(9, 6, t) - 0.6, SLP[1] + 8); flag.scale.setScalar(backOut((t - 61.5) / 0.3)); flag.rotation.z = Math.sin(t * 2) * 0.03; }
  hand.visible = t >= 12.1 && t < 14.6; if (hand.visible) { const c = cat(Math.min(t, 14.29)); hand.scale.setScalar(1.5); hand.rotation.set(0, 0.3, 0); const up = t > 14.3 ? (t - 14.3) * 200 : 0; hand.position.set(5 + Math.sin(t * 2.6) * 0.5, c.y + 60 + up, -62 - 6); fingers.forEach(({ pv, p2 }, i) => { if (i && i < 4) { pv.rotation.x = 0.9; p2.rotation.x = 1.3; } }); }
  SHEEP.forEach((S, j) => { const q = sheepAt(j, t); S.q = q; S.g.visible = q.vis; if (!q.vis) return; S.g.rotation.order = 'YXZ'; S.g.rotation.set(0, Math.PI / 2 - q.h, 0); S.g.position.set(q.s, q.y, q.l); S.hd.rotation.x = q.chew ? 0.35 + Math.sin(t * 9 + j) * 0.08 : Math.sin(t * 2 + j) * 0.12; S.lg.forEach((p, i) => p.rotation.x = q.leg ? Math.sin(t * 14 + i * 1.7 + j) * 0.6 : 0); });
  // particles
  let ci = 0, di = 0; BURSTS.forEach(([t0, p0, n_, v, up, size, cols, life, wat], bi) => { const a = t - t0; if (a < 0 || a > life) return; const p = SL(p0[0], p0[2], p0[1]), fl = wat ? -8.6 : 0.2; for (let j = 0; j < n_; j++) { if ((wat ? di : ci) >= CRN) break; const h1 = HR[(j * 3 + bi * 97) % 3999], h2 = HR[(j * 3 + 1 + bi * 97) % 3999], an = HR[(j * 3 + 2 + bi * 97) % 3999] * 6.283; const r = v * (0.1 + 1.2 * h1) * a, y = p.y + up * (0.2 + 1.1 * h2) * a - 17 * a * a; _o.position.set(p.x + Math.cos(an) * r, Math.max(fl, y), p.z + Math.sin(an) * r); _o.rotation.set(a * 8 + j, a * 6, 0); _o.scale.setScalar(size * (0.6 + h2 * 0.8) * (a > life - 0.25 ? (life - a) / 0.25 : 1) * (wat && y < fl ? 0.01 : 1)); _o.updateMatrix(); const M = wat ? dropI : crumbI, q = wat ? di++ : ci++; M.setMatrixAt(q, _o.matrix); M.setColorAt(q, cols[j % cols.length]); } });
  let pi = 0; const puff = (s, y, l, r, o, col) => { if (pi >= puffs.length || r <= 0) return; const m = puffs[pi++]; m.visible = true; m.position.copy(SL(s, l, y)); m.scale.setScalar(r); m.material.opacity = o; m.material.color.set(col); };
  PUFFS.forEach(([t0, p, n_, r, s, col]) => { const a = t - t0; if (a < 0 || a > 1.2) return; for (let j = 0; j < n_; j++) { const an = j / n_ * 6.283 + 0.3, d = r * (0.4 + (1 - Math.exp(-a * 3.2)) * (0.8 + (j % 3) * 0.2)); puff(p[0] + Math.cos(an) * d, p[1] + 0.8 + a * (1.5 + j % 3) * 1.5, p[2] + Math.sin(an) * d * 0.8, s * (0.5 + a * 0.6) * (1 - ss(0.7, 1.2, a)), 0.9 * (1 - a / 1.2), col); } });
  let si = 0; const spr = (p, s, tex, op = 1) => { if (si >= sprites.length) return; const m = sprites[si++]; m.visible = true; m.position.copy(p); m.scale.setScalar(s); m.material.opacity = op; if (m.material.map !== tex) { m.material.map = tex; m.material.needsUpdate = true; } };
  if (t > 48.5 && t < 51.3) for (let j = 0; j < 9; j++) { const q = (t * 0.55 + HR[j + 50]) % 1; spr(SL((HR[j] - 0.5) * 46, -14, 26 + q * 26), 5 * Math.min(1, q * 5), BUB.heart, q > 0.75 ? (1 - q) * 4 : 1); }
  if (t > 55.9 && t < T_WAKE) for (let j = 0; j < 3; j++) { const q = (t * 0.4 + j / 3) % 1; if (n > 28) break; spr(SL(SLP[0] - 50 - q * 9 + Math.sin(q * 7) * 2, 14, 22 + q * 26), 4 + q * 6, zTex, q > 0.8 ? (1 - q) * 5 : 1); }
  if (n === 14) for (let j = 0; j < 3; j++) { if (t > 26.3) break; const a = t * 5 + j * 2.09; spr(SL(4 + Math.cos(a) * 2.1, 10.4 + Math.sin(a) * 2.1, 4.9), 1.2, starTex); }
  for (let i = 0; i < N; i++) {
    const v = V[i], o = state(i, t); v.o = o; v.root.visible = o.vis !== false && !(HV && HV.has(i)); if (!v.root.visible) continue; v.root.rotation.order = 'YXZ'; v.root.rotation.set(o.rx || 0, Math.PI / 2 - o.h, o.rz || 0); const p = SL(o.s, o.l, o.y);
    if (o.rx || o.rz) { const c = PIV.clone().applyEuler(v.root.rotation); v.root.position.copy(p).add(PIV).sub(c); } else v.root.position.copy(p);
    const mv = o.sp > 1, ph = o.w, sit = o.sit;
    v.body.position.y = (mv ? Math.abs(Math.sin(ph)) * 0.5 : Math.sin(t * 2.2 + v.seed) * 0.04) - (sit ? 0.6 : 0); v.body.rotation.set(0, 0, 0); v.skinMat.color.copy(v.skin0); v.tunicMat.color.copy(v.tunic0);
    const [aL, aR] = v.arms; aL.rotation.set(0, 0, 0); aR.rotation.set(0, 0, 0); let hx = -0.32 - (o.look || 0) * 0.5, hz = o.hz || 0;
//@@POSES
    v.feet.forEach((ft, s) => { const lf = mv ? Math.max(0, Math.sin(ph + s * Math.PI)) * 0.6 : 0; const kk = o.kick ? Math.sin(t * 17 + s * Math.PI) * 0.45 : 0; ft.position.set((s ? 1 : -1) * 0.55, 0.3 + lf + (sit ? 0.15 : 0), 0.1 + (mv ? Math.sin(ph + s * Math.PI) * 0.45 : 0) + (sit ? 0.9 : 0) + kk); });
    let fk = o.fk; if (!fk) fk = ((t + v.seed * 3) % 9 < 1.5 && !mv) ? 'happy' : ((t + v.blink) % 3.7 < 0.13 ? 'blink' : 'calm'); if (v.faceMat.map !== FACES[fk]) { v.faceMat.map = FACES[fk]; v.faceMat.needsUpdate = true; }
    v.head.rotation.set(hx, 0, hz);
    if (o.bub && o.bt > 0) { v.bub.visible = true; if (v.bub.material.map !== BUB[o.bub]) { v.bub.material.map = BUB[o.bub]; v.bub.material.needsUpdate = true; } const s = 2.6 * backOut(o.bt / 0.25); v.bub.scale.set(s, s, 1); v.bub.position.set(0.8, 7.3, 0); } else v.bub.visible = false;
  }
  for (const [M, n_] of [[crumbI, ci], [dropI, di]]) { for (let j = n_; j < CRN; j++) M.setMatrixAt(j, ZERO_M); M.instanceMatrix.needsUpdate = true; M.instanceColor.needsUpdate = true; }
  for (let j = pi; j < puffs.length; j++) puffs[j].visible = false; for (let j = si; j < sprites.length; j++) sprites[j].visible = false;
}
// What blocks the camera is decided ONCE per shot (sampled over the whole shot), so nothing can pop mid-shot.
const HID = {}; const NOHIDE = [3, 10, 25, 26, 27, 28], KEEPH = { 15: [MH], 16: [MH], 17: [MH], 27: CTI, 28: CTI, 29: CTI, 30: CTI };
function hidden(n) {
  if (HID[n]) return HID[n]; const H = HID[n] = { h: new Set(), t: new Set(), v: new Set(), sh: new Set() }; const a = n ? SHOTS[n - 1] : 0, b = SHOTS[n] ?? TOTAL; const wide = NOHIDE.includes(n);
  for (let q = 0; q <= 10; q++) { const t = lerp(a, b - 0.02, q / 10), st = simTime(t); update(st, t); shot(t, st); camera.updateMatrixWorld(); const cp = camera.position.clone(), dir = V3(0, 0, 0); camera.getWorldDirection(dir); const FD = cp.distanceTo(FOCUS), tf = Math.tan(camera.fov * Math.PI / 360);
    const blocks = (p, r, frac, wd = 0.9) => { const v = p.clone().sub(cp), al = v.dot(dir); if (al < -r || al > FD * frac) return false; return v.sub(dir.clone().multiplyScalar(al)).length() < al * tf * wd + r; };
    houses.forEach((h, k) => { if ((KEEPH[n] || []).includes(k) || !h.vis) return; const p = h.outer.position.clone(); p.y += 4; if (p.distanceTo(cp) < 24 || (n === 31 && HSL[k][1] > 0) || (!wide && blocks(p, 6, 0.7, 0.6))) H.h.add(k); });
    window.TREEINST.forEach((T, k) => { const p = V3(T.x, 6, T.z); if ((n === 31 && TSL[k][1] > 0) || Math.hypot(T.x - cp.x, T.z - cp.z) < 24 && cp.y < 40 || (!wide && blocks(p, 3, 0.8, 0.7))) H.t.add(k); });
    V.forEach((v, i) => { if (SPECIAL.includes(i) || !v.root.visible) return; const p = v.root.position.clone(); p.y += 3; if ((n === 31 && i !== 0) || p.distanceTo(cp) < (wide ? 13 : n === 14 ? 13 : n > 21 && n < 25 ? 43 : 33) || (!wide && blocks(p, 2.4, 0.85, 0.7))) H.v.add(i); });
    SHEEP.forEach((S, i) => { if (!S.q.vis) return; const p = SL(S.q.s, S.q.l, S.q.y + 2); if (p.distanceTo(cp) < 17 || (!wide && blocks(p, 2.4, 0.95, 0.8))) H.sh.add(i); }); }
  return H;
}
let curH = -1; const hideOccluders = (t, st) => { const n = shotN(t); if (!HID[n]) HV = null; const H = hidden(n); HV = H.v; update(st, t); shot(t, st); if (curH !== n) { curH = n; const dirty = new Set(); window.TREEINST.forEach((T, k) => { T.hidden = H.t.has(k); T.parts.forEach(([m, i, mx]) => { m.setMatrixAt(i, T.hidden ? ZERO_M : mx); dirty.add(m); }); }); dirty.forEach(m => m.instanceMatrix.needsUpdate = true); } H.h.forEach(k => houses[k].outer.visible = false); H.v.forEach(i => V[i].root.visible = false); H.sh.forEach(i => SHEEP[i].g.visible = false); };
//@@TAIL
