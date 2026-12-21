// ================= GIANT CHICKEN EPISODE =================
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const C = h => new THREE.Color(h);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const U = V3(D.U[0], 0, D.U[1]), A = V3(D.A[0], 0, D.A[1]);   // U = screen right (s), A = camera side (l)
const SL = (s, l, h = 0) => V3(U.x * s + A.x * l, h, U.z * s + A.z * l);
const YAW = Math.atan2(A.x, A.z);
const FW = h => { const c = Math.cos(h), s = Math.sin(h); return Math.atan2(U.z * c + A.z * s, U.x * c + A.x * s); };
const TOTAL = 70.0, NF = Math.round(TOTAL * FPS);
const COLD = 3.3, CARD = 4.0;
const T_HAND = 12.9, T_DROP = 15.4, T_LAND = 16.0, T_PECK = 24.3, T_HOP = 31.5, T_SIT = 32.1, T_LAY = 35.9, T_TIP = 37.0, T_ROLL = 37.3, T_STOP = 41.5, T_WOB = 44.4, T_HATCH = 47.2, T_BUMP = 57.6, T_REL = 62.2, T_CRACK2 = 64.4, T_CAST = 1e9, T_POP = 1e9;
const simTime = t => t < 1.75 ? 38.7 + t * 0.6 : t < COLD ? 39.75 + (t - 1.75) * 0.42 : t < CARD ? 4 : t;
const BOBI = 0, TIMI = 1, MIKEI = 3, STEVEI = 4;
const SPECIAL = [BOBI, TIMI, MIKEI];
const HSL = houses.map(h => [h.base.x * U.x + h.base.z * U.z, h.base.x * A.x + h.base.z * A.z]);
const MH = D.mikeH, INNER = D.inner;
const G = new THREE.Group(); G.rotation.y = YAW; scene.add(G);
const hrg = mulberry(5); const HR = Array.from({ length: 4001 }, () => hrg());
const mesh = (geo, mat, p, par = G, sh = true) => { const m = new THREE.Mesh(geo, mat); if (p) m.position.set(...p); m.castShadow = sh; par.add(m); return m; };
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
//@@LOOKS
//@@SHEEP
//@@HAND
//@@CLOUDS
const skyC = [[-90, 120, -190, 16], [70, 140, -200, 18], [-20, 165, -220, 17], [130, 118, -170, 13], [-150, 130, -150, 14], [14, 150, -90, 12], [200, 120, -60, 14]].map(a => mkCloud(...a));
function link(m, a, b) { const p = V3(...a), q = V3(...b), d = q.clone().sub(p); m.position.copy(p).add(q).multiplyScalar(0.5); m.scale.set(1, Math.max(0.01, d.length()), 1); m.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); }

// ---------- THE HEN (local space: +z = forward, +y = up) ----------
const WH = '#fbf8f1', WHD = '#e4dccd', RED = '#e8322f', BEAK = '#ffb21e', LEG = '#ff9a1a', INK = '#2a1a22';
const whM = toon(WH), whdM = toon(WHD), redM = toon(RED), bkM = toon(BEAK), lgM = toon(LEG), inkM = new THREE.MeshBasicMaterial({ color: INK }), eyeW = toon('#ffffff');
const HEN = new THREE.Group(); G.add(HEN);
const hBody = mesh(new THREE.SphereGeometry(1, 48, 32), whM, null, HEN); hBody.receiveShadow = true;
const hBib = mesh(new THREE.SphereGeometry(1, 32, 24), whM, null, HEN);
const hTail = new THREE.Group(); HEN.add(hTail);
[[-5, 0.5, -0.5], [0, 0, 0], [5, 0.5, 0.5]].forEach(([x, r, q], i) => { const f = mesh(new THREE.ConeGeometry(5.5, 22, 16), i === 1 ? whM : whdM, [x, 9, -3], hTail); f.scale.z = 0.45; f.rotation.set(-0.55, 0, -x * 0.05); });
const hWings = [-1, 1].map(s => { const p = new THREE.Group(); HEN.add(p); const w = mesh(new THREE.SphereGeometry(1, 28, 20), whdM, [s * 2.5, -9, -3], p); w.scale.set(4.5, 12, 16); w.rotation.x = 0.25; return p; });
const hNeck = mesh(new THREE.CylinderGeometry(9.5, 11, 1, 24), whM, null, HEN);
const hHead = new THREE.Group(); hHead.rotation.order = 'YXZ'; HEN.add(hHead);
mesh(new THREE.SphereGeometry(12, 40, 28), whM, [0, 0, 0], hHead);
for (const [p, r] of [[[0, 11.5, -4.5], 4.4], [[0, 13.6, 0.4], 5.0], [[0, 12.2, 5.4], 4.0]]) mesh(new THREE.SphereGeometry(r, 18, 14), redM, p, hHead).scale.z = 0.7;
const bU = new THREE.ConeGeometry(3.3, 9, 18); bU.rotateX(Math.PI / 2); mesh(bU, bkM, [0, -0.6, 13.6], hHead).scale.y = 0.75;
const jaw = new THREE.Group(); jaw.position.set(0, -2.6, 10.8); hHead.add(jaw); const bL = new THREE.ConeGeometry(2.4, 6.5, 14); bL.rotateX(Math.PI / 2); mesh(bL, bkM, [0, 0, 3.2], jaw).scale.y = 0.6;
const watt = mesh(new THREE.SphereGeometry(1, 16, 12), redM, [0, -8.2, 10.4], hHead); watt.scale.set(2.3, 3.9, 2.1);
const hEyes = [-1, 1].map(s => { const g = new THREE.Group(); g.position.set(s * 5.3, 2.8, 9.4); hHead.add(g); const w = mesh(new THREE.SphereGeometry(3.9, 20, 14), eyeW, [0, 0, 0], g, false); w.scale.z = 0.6; const p = mesh(new THREE.SphereGeometry(2.2, 16, 12), inkM, [0, 0, 1.6], g, false); p.scale.z = 0.5; const hl = mesh(new THREE.SphereGeometry(0.7, 8, 6), new THREE.MeshBasicMaterial({ color: '#fff' }), [0.8, 0.9, 2.8], g, false); const br = mesh(new THREE.BoxGeometry(6.4, 1.3, 1.2), inkM, [0, 4.6, 1.2], g, false); return { g, p, hl, br, s }; });
const hLegs = [-1, 1].map(s => { const leg = mesh(new THREE.CylinderGeometry(1.7, 2.0, 1, 12), lgM, null, HEN); const ft = new THREE.Group(); HEN.add(ft); for (const a of [-0.55, 0, 0.55]) { const c = new THREE.ConeGeometry(1.1, 7.5, 10); c.rotateX(Math.PI / 2); const m = mesh(c, lgM, [Math.sin(a) * 3.5, 0.6, Math.cos(a) * 3.5], ft); m.rotation.y = a; } mesh(new THREE.SphereGeometry(1.8, 12, 10), lgM, [0, 0.8, 0], ft); return { leg, ft, s }; });
const blinkAt = (t, ph = 0) => (t + ph) % 3.1 < 0.14 ? 1 : 0;
function hen(t) {
  const o = { vis: true, s: 0, l: -62, y: 0, yaw: 0, by: 31, pitch: 0, H: null, hrx: 0, hry: 0, hrz: 0, wing: 0, mo: 0, blink: blinkAt(t), pup: [0, 0], ps: 1, brow: 0, legs: 1, dang: 0, sq: 0, walk: 0, wph: 0 };
  const H0 = () => [0, o.by + 27, 17];
  if (t < T_HAND) { o.vis = false; return o; }
  if (t < T_LAND) { o.y = t < T_DROP ? lerp(170, 44, ss(T_HAND, T_DROP, t)) : 44 * (1 - ((t - T_DROP) / (T_LAND - T_DROP)) ** 2); o.dang = 1; o.wing = 0.55 + 0.45 * Math.sin(t * 34); o.mo = 0.5 + 0.5 * Math.sin(t * 9); o.ps = 0.7; o.hrz = 0.15 * Math.sin(t * 3); o.blink = 0; o.H = H0(); return o; }
  if (t < 19.8) { const x = t - T_LAND; o.sq = 0.32 * Math.exp(-x * 5) * Math.cos(x * 15); o.H = H0(); o.hry = x < 1 ? 0 : 0.5 * Math.sin((t - 17) * 3.2); o.mo = t > 16.9 && t < 17.4 ? 1 : 0; o.wing = t < 17.4 ? 0.5 + 0.5 * Math.sin(t * 30) : 0; o.pup = [o.hry * -1.2, 0]; return o; }
  if (t < 27.2) { o.l = -28; o.s = -4; const H = H0(); o.H = [0, o.by + 21, 25]; o.hrx = 0.42; o.hrz = t < 22.6 ? 0.38 * ss(20.2, 20.8, t) - 0.7 * ss(21.4, 21.8, t) : -0.32; o.pup = [0, -1.0]; o.ps = t > 22.6 ? 0.6 : 1; o.brow = t > 22.6 ? 1 : 0;
    if (t > 22.6 && t < 24.0) { const w = Math.sin((t - 22.6) * 18) * 0.6; o.H[0] += w; o.H[2] -= 3 * ss(22.6, 23.6, t); o.blink = 0; }
    if (t >= 24.0) { const k = t < T_PECK ? ss(24.0, T_PECK, t) : 1 - ss(24.9, 25.35, t); o.H = mix3([0, o.by + 21, 22], [0, 9, 36], k); o.hrx = lerp(0.42, 1.25, k); o.hrz = lerp(-0.32, 0, k); o.pitch = 0.25 * k; o.brow = t < 24.9 ? 1 : 0; o.ps = 1; o.blink = t > T_PECK && t < 24.9 ? 1 : o.blink; if (t > T_PECK && t < 24.9) o.H[0] += Math.sin(t * 40) * 0.4; }
    if (t > 25.35) { o.H = H0(); o.hrx = -0.15; o.mo = t > 25.5 && t < 26.0 ? 1 : 0; o.hry = 0.25 * Math.sin(t * 4); o.brow = 0; } return o; }
  if (t < T_HOP) { const k = clamp((t - 27.2) / 3.2, 0, 1), a = [94, -34], b = [124, -10]; o.s = lerp(a[0], b[0], Math.min(1, k * 1.15)); o.l = lerp(a[1], b[1], Math.min(1, k * 1.15)); o.yaw = Math.atan2(b[0] - a[0], b[1] - a[1]); const wk = k < 0.87 ? 1 : 0; o.walk = wk; o.wph = t * 9; o.by = 31 + wk * Math.abs(Math.sin(t * 9)) * 1.4; o.H = H0(); o.H[2] += wk * 4 * Math.sin(t * 9); if (t > 30.4) { o.yaw = lerp(o.yaw, Math.atan2(150 - b[0], 0 - b[1]), ss(30.4, 30.7, t)); o.H = [0, o.by + 22, 23]; o.hrx = 0.5; o.pup = [0, -1]; o.mo = 0; } return o; }
  if (t < T_LAY) { const x = clamp((t - T_HOP) / (T_SIT - T_HOP), 0, 1); const a = [124, -10]; if (t < T_SIT) { o.s = lerp(a[0], 150, x); o.l = lerp(a[1], 0, x); o.y = 16 * Math.sin(x * Math.PI); o.yaw = lerp(Math.atan2(26, 10), 0, ss(0, 0.8, x)); o.wing = 0.5 + 0.5 * Math.sin(t * 30); o.legs = 1 - x; o.by = lerp(31, 22, x); o.H = H0(); o.mo = 1; return o; }
    const q = t - T_SIT; o.s = 150; o.l = 0; o.y = 2.0; o.by = 22; o.legs = 0; o.sq = 0.28 * Math.exp(-q * 5) * Math.cos(q * 14); o.H = H0(); o.hry = q < 1.2 ? 0 : 0.35 * Math.sin((t - 33.3) * 2.0); o.blink = t > 33.0 && t < 34.2 ? 1 : o.blink; o.wing = t > 34.3 && t < 34.9 ? 0.3 + 0.3 * Math.sin(t * 25) : 0; return o; }
  if (t < 36.6) { const x = clamp((t - T_LAY) / 0.7, 0, 1); o.s = 150; o.l = lerp(0, -34, x); o.y = 2 + 22 * Math.sin(x * Math.PI); o.by = lerp(22, 31, ss(0, 0.3, x)); o.legs = ss(0, 0.3, x); o.wing = 0.55 + 0.45 * Math.sin(t * 32); o.mo = 1; o.H = H0(); o.hrx = -0.3; o.ps = 0.75; o.blink = 0; return o; }
  // proud mum on the cliff
  o.s = 150; o.l = -34; o.H = H0(); const x = t - 36.6; o.sq = x < 1 ? 0.2 * Math.exp(-x * 6) * Math.cos(x * 15) : 0; o.yaw = -0.5; o.H[2] += 2.5 * Math.sin(t * 5) * (t < 41.8 ? 1 : 0); o.mo = t < 37.0 ? 1 : 0; o.hrx = -0.1; return o;
}
function setHen(o, t) {
  HEN.visible = o.vis; if (!o.vis) return; HEN.position.set(o.s, o.y, o.l); HEN.rotation.set(0, o.yaw, 0); const sq = 1 - o.sq; HEN.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
  const by = o.by; hBody.position.set(0, by, -2); hBody.scale.set(22, 20, 25); hBody.rotation.x = o.pitch; hBib.position.set(0, by + 6, 13); hBib.scale.set(15, 15, 11);
  hTail.position.set(0, by + 10, -22); hTail.rotation.x = -0.15 + 0.08 * Math.sin(t * 2.3);
  hWings.forEach((w, i) => { const s = i ? 1 : -1; w.position.set(s * 20.5, by + 9, 1); w.rotation.set(0, 0, s * o.wing * 1.15); });
  const H = o.H; hHead.position.set(...H); hHead.rotation.set(o.hrx, o.hry, o.hrz); link(hNeck, [0, by + 12, 8], [H[0], H[1] - 3, H[2] - 3]);
  jaw.rotation.x = o.mo * 0.55;
  hEyes.forEach(e => { e.g.scale.y = 1 - 0.92 * o.blink; e.p.position.set(o.pup[0], o.pup[1], 1.6); e.p.scale.set(o.ps, o.ps, 0.5 * o.ps); e.hl.visible = o.blink < 0.5; e.br.visible = o.brow > 0.5; e.br.rotation.z = e.s * -0.35; e.br.position.set(e.s * -0.6, 4.2, 1.2); });
  hLegs.forEach((L, i) => { const s = L.s; L.leg.visible = L.ft.visible = o.legs > 0.05; if (!L.leg.visible) return; const step = o.walk ? Math.sin(o.wph + i * Math.PI) : 0; const hip = [s * 8, by - 14, 1]; let ft = o.dang ? [s * 8.5 + Math.sin(t * 20 + i) * 1.5, by - 34, 2 + Math.sin(t * 17 + i) * 2] : [s * 9, Math.max(0, step) * 3, 4 + step * 6]; ft = mix3([s * 8, by - 18, 1], ft, o.legs); link(L.leg, hip, [ft[0], ft[1] + 1, ft[2]]); L.ft.position.set(...ft); L.ft.rotation.x = o.dang ? 0.9 : 0; });
}

// ---------- eggs ----------
const eggTex = (() => { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#fff1dc'; x.fillRect(0, 0, 512, 256); const r = mulberry(11); for (let i = 0; i < 70; i++) { x.fillStyle = i % 3 ? '#d9a978' : '#c08a5c'; x.beginPath(); x.ellipse(r() * 512, 20 + r() * 216, 3 + r() * 9, 2 + r() * 6, r() * 3, 0, 7); x.fill(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; })();
const eggM = new THREE.MeshToonMaterial({ map: eggTex, gradientMap: grad, side: THREE.DoubleSide });
const JAG = a => { const u = (a / (2 * Math.PI) * 9 + 9) % 1; return 0.06 + 0.22 * Math.abs(u - 0.5) * 2; };
const halves = (() => { const g = new THREE.SphereGeometry(1, 54, 36).toNonIndexed(); const P_ = g.attributes.position.array, N_ = g.attributes.normal.array, UV = g.attributes.uv.array; const out = [[[], [], []], [[], [], []]];
  for (let i = 0; i < P_.length / 9; i++) { let cx = 0, cy = 0, cz = 0; for (let j = 0; j < 3; j++) { cx += P_[i * 9 + j * 3]; cy += P_[i * 9 + j * 3 + 1]; cz += P_[i * 9 + j * 3 + 2]; } const top = cy / 3 > JAG(Math.atan2(cz, cx)) ? 0 : 1; out[top][0].push(...P_.slice(i * 9, i * 9 + 9)); out[top][1].push(...N_.slice(i * 9, i * 9 + 9)); out[top][2].push(...UV.slice(i * 6, i * 6 + 6)); }
  return out.map(([p, n, u]) => { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); q.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); return q; }); })();
const crackG = (() => { const pts = []; for (let i = 0; i <= 180; i++) { const a = i / 180 * Math.PI * 2, y = JAG(a), r = Math.sqrt(1 - y * y) * 1.012; pts.push(V3(Math.cos(a) * r, y, Math.sin(a) * r)); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 360, 0.022, 6, true); })();
const mkEgg = () => { const g = new THREE.Group(); G.add(g); const top = mesh(halves[0], eggM, null, g), bot = mesh(halves[1], eggM, null, g); const cr = mesh(crackG, inkM, null, g, false); return { g, top, bot, cr }; };
const EGG = mkEgg(), EGG2 = mkEgg();
const ER = [9, 11];   // giant egg radius (side, long)
const rollS = t => t < T_ROLL ? 150 : t < 40.19 ? 150 - 45 * (t - T_ROLL) : 20 - 22 * (1 - (1 - clamp((t - 40.19) / 1.31, 0, 1)) ** 2);
function egg(t) {
  const o = { vis: t >= T_LAY, s: 150, l: 0, y: 13, rx: 0, rz: 0, sc: 1, crack: 0, top: null, wob: 0, bot: true };
  if (!o.vis) return o;
  if (t < T_ROLL) { const x = t - T_LAY; o.sc = backOut(clamp(x / 0.3, 0, 1)); o.wob = t > 36.4 ? 0.1 * Math.sin(t * 20) : 0; const k = ss(T_TIP, T_ROLL, t); o.rx = k * Math.PI / 2; o.y = lerp(13, 9, k); o.rz = o.wob; return o; }
  if (t < 41.8) { o.s = rollS(t); o.rx = Math.PI / 2; o.y = 9 + 0.6 * Math.abs(Math.sin((150 - o.s) / 9)); o.rz = (150 - o.s) / 9; return o; }
  o.s = -2; o.l = 0; o.y = 11; if (t > 55.4) { o.vis = false; return o; }
  if (t < T_HATCH) { const w = t > T_WOB ? Math.sin((t - T_WOB) * 13) * (0.05 + 0.08 * ss(T_WOB, 46.8, t)) : 0; o.rz = w; o.crack = ss(T_WOB + 0.4, 46.6, t); o.y += Math.max(0, Math.sin((t - 45.0) * 26)) * 0.8 * ss(45.5, 46.5, t); return o; }
  const x = t - T_HATCH; o.crack = 0; o.opened = true; o.top = [lerp(0, -14, x / 1.4), 11 + 34 * x - 30 * x * x, 6 * x, x * 5]; if (x > 1.5) o.top = null; return o;
}
function setEgg(E, o, R) {
  E.g.visible = o.vis; if (!o.vis) return; E.g.position.set(o.s, o.y, o.l); E.g.rotation.order = 'ZXY'; E.g.rotation.set(o.rx, 0, o.rz); E.g.scale.set(R[0] * o.sc, R[1] * o.sc, R[0] * o.sc);
  E.bot.visible = o.bot; E.cr.visible = o.crack > 0.01; if (E.cr.visible) E.cr.geometry.setDrawRange(0, Math.floor(E.cr.geometry.index.count * o.crack / 3) * 3);
  if (o.top) { E.top.position.set(o.top[0] / (R[0] * o.sc), (o.top[1] - o.y) / (R[1] * o.sc), o.top[2] / (R[0] * o.sc)); E.top.rotation.set(o.top[3], 0, o.top[3] * 0.6); E.top.visible = true; } else { E.top.position.set(0, 0, 0); E.top.rotation.set(0, 0, 0); E.top.visible = !o.opened; }
}

// ---------- chicks (unit size, scaled) ----------
const YEL = toon('#ffdc3a'), YEL2 = toon('#ffc61a');
function mkChick() {
  const g = new THREE.Group(); G.add(g); const b = new THREE.Group(); g.add(b);
  mesh(new THREE.SphereGeometry(1, 32, 24), YEL, [0, 1, 0], b).scale.set(1, 0.95, 1.02);
  const hd = new THREE.Group(); hd.position.set(0, 1.95, 0.18); b.add(hd); mesh(new THREE.SphereGeometry(0.74, 28, 20), YEL, [0, 0, 0], hd);
  for (const [x, r] of [[-0.12, -0.35], [0.02, 0], [0.14, 0.35]]) { const c = mesh(new THREE.ConeGeometry(0.1, 0.42, 8), YEL2, [x, 0.8, -0.05], hd); c.rotation.z = r; }
  const bk = new THREE.ConeGeometry(0.17, 0.36, 12); bk.rotateX(Math.PI / 2); mesh(bk, bkM, [0, -0.08, 0.8], hd).scale.y = 0.75;
  const eyes = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * 0.28, 0.12, 0.64); hd.add(e); mesh(new THREE.SphereGeometry(0.12, 12, 10), inkM, [0, 0, 0], e, false).scale.z = 0.5; mesh(new THREE.SphereGeometry(0.04, 6, 5), new THREE.MeshBasicMaterial({ color: '#fff' }), [0.04, 0.05, 0.06], e, false); return e; });
  for (const s of [-1, 1]) { const c = mesh(new THREE.CircleGeometry(0.12, 16), new THREE.MeshBasicMaterial({ color: '#ff9aa8', transparent: true, opacity: 0.8 }), [s * 0.46, -0.12, 0.6], hd, false); c.rotation.y = s * 0.6; }
  const wings = [-1, 1].map(s => { const p = new THREE.Group(); p.position.set(s * 0.9, 1.35, 0); b.add(p); const w = mesh(new THREE.SphereGeometry(1, 16, 12), YEL2, [s * 0.12, -0.35, -0.05], p); w.scale.set(0.2, 0.45, 0.42); return p; });
  const feet = [-1, 1].map(s => { const f = new THREE.Group(); f.position.set(s * 0.38, 0.04, 0.35); g.add(f); for (const a of [-0.5, 0, 0.5]) { const c = new THREE.ConeGeometry(0.07, 0.4, 6); c.rotateX(Math.PI / 2); const m = mesh(c, bkM, [Math.sin(a) * 0.18, 0, Math.cos(a) * 0.18], f); m.rotation.y = a; } return f; });
  return { g, b, hd, eyes, wings, feet };
}
const CK = mkChick(), CK2 = mkChick();
const E0 = [-2, 0];   // where the giant egg stops and hatches
function chick(t) {
  const o = { vis: t >= T_HATCH, s: E0[0], l: E0[1], y: 2.5, yaw: 0, S: 7, lean: 0, tilt: 0, wing: 0, blink: blinkAt(t, 0.7), sq: 0, feet: false };
  if (!o.vis) return o;
  if (t < 50.2) { const x = t - T_HATCH; o.y = lerp(-4, 2.5, backOut(clamp(x / 0.45, 0, 1))); o.sq = x < 1 ? 0.25 * Math.exp(-x * 5) * Math.cos(x * 16) : 0; o.wing = x < 1.2 ? 0.5 + 0.5 * Math.sin(t * 28) : 0; o.blink = x < 0.5 ? 1 : o.blink; o.tilt = x > 1.4 ? 0.3 * Math.sin((t - 48.6) * 3) : 0; o.yaw = 0.2; return o; }
  if (t < 55.4) { o.yaw = Math.atan2(-6 - E0[0], 13 - E0[1]); o.lean = 0.42 + 0.06 * Math.sin(t * 6); o.tilt = 0.25 * Math.sin(t * 5); o.blink = t > 50.6 && t < 51.6 ? 1 : o.blink; o.wing = t > 53 ? 0.2 + 0.2 * Math.sin(t * 22) : 0; return o; }
  if (t < 58.3) { const b = bob(t); o.feet = true; o.yaw = Math.PI / 2; o.l = 46; o.y = 0; if (t < T_BUMP) { o.s = b.s - 13; o.y = Math.abs(Math.sin(t * 7.5)) * 2.4; } else { const x = t - T_BUMP; o.s = b.s - 13 + 6 * ss(0, 0.35, x); o.y = 0; o.sq = x > 0.3 ? 0.18 * Math.exp(-(x - 0.3) * 6) * Math.cos((x - 0.3) * 18) : 0; o.blink = x > 0.35 && x < 0.6 ? 1 : o.blink; } o.wing = 0.15 + 0.15 * Math.sin(t * 15); return o; }
  if (t < 60.5) { o.s = -1.5; o.l = 45; o.y = 0; o.yaw = Math.PI / 2 - 0.3; o.blink = 1; o.sq = 0.04 * Math.sin(t * 2.4); o.lean = 0.08; return o; }
  if (t < 66.6) { o.vis = false; return o; }
  o.s = -1; o.l = 9; o.y = 0; o.feet = true; o.yaw = 0; o.tilt = 0.2 * Math.sin(t * 2); if (t > 66.6) { o.lean = 0.3 * ss(66.6, 67.2, t); o.blink = t > 67.4 ? 1 : 0; o.wing = 0.15 + 0.15 * Math.sin(t * 16); } return o;
}
function chick2(t) {
  const o = { vis: t >= T_CRACK2, s: 0, l: 0, y: 0, yaw: 0, S: 0.48, lean: 0, tilt: 0, wing: 0, blink: blinkAt(t, 0.3), sq: 0, feet: false };
  if (!o.vis) return o; const p = PAN(); const x = t - T_CRACK2; o.s = p[0]; o.l = p[2]; o.y = p[1] + lerp(-0.6, 0.1, backOut(clamp(x / 0.35, 0, 1))); o.yaw = -0.6; o.wing = x < 1 ? 0.5 + 0.5 * Math.sin(t * 30) : 0; o.blink = x < 0.4 ? 1 : o.blink; o.tilt = x > 1.0 ? 0.35 * Math.sin(t * 4) : 0; if (t > 66.6) { o.blink = t > 67.4 ? 1 : 0; o.lean = 0.2; } return o;
}
function setChick(K, o) {
  K.g.visible = o.vis; if (!o.vis) return; K.g.position.set(o.s, o.y, o.l); K.g.rotation.set(0, o.yaw, 0); const sq = 1 - o.sq; K.g.scale.set(o.S / Math.sqrt(sq), o.S * sq, o.S / Math.sqrt(sq));
  K.b.rotation.x = o.lean; K.hd.rotation.z = o.tilt; K.eyes.forEach(e => e.scale.y = 1 - 0.88 * o.blink); K.wings.forEach((w, i) => w.rotation.z = (i ? 1 : -1) * o.wing * 1.2); K.feet.forEach(f => f.visible = o.feet);
}

// ---------- props ----------
const wood = toon('#a8703c'), woodD = toon('#7a4b2a');
const mkTable = () => { const g = new THREE.Group(); G.add(g); mesh(new THREE.CylinderGeometry(2.1, 2.1, 0.35, 20), wood, [0, 2.1, 0], g); mesh(new THREE.CylinderGeometry(0.35, 0.6, 2, 10), woodD, [0, 1, 0], g); return g; };
const TB = [3.6, 24.5];
const table = mkTable(); table.position.set(TB[0], 0, TB[1]);
const panG = new THREE.Group(); G.add(panG); { const pm = toon('#4a4a58'); mesh(new THREE.CylinderGeometry(1.05, 0.9, 0.32, 24), pm, [0, 0.16, 0], panG); mesh(new THREE.CylinderGeometry(0.88, 0.88, 0.05, 24), toon('#2c2c36'), [0, 0.3, 0], panG, false); const h = mesh(new THREE.BoxGeometry(0.22, 0.14, 1.5), toon('#6b4226'), [0, 0.24, -1.65], panG); }
const toast = new THREE.Group(); G.add(toast); { const t1 = mesh(new RoundedBoxGeometry(0.95, 0.95, 0.22, 2, 0.1), toon('#e8b46a'), [0, 0.5, 0], toast); const c = mesh(new RoundedBoxGeometry(0.75, 0.75, 0.24, 2, 0.08), toon('#f6dca4'), [0, 0.5, 0.01], toast, false); toast.position.set(TB[0] - 1.2, 2.27, TB[1] + 0.5); toast.rotation.set(-0.25, 0.5, 0); }
const PAN = () => [TB[0] + 0.6, 2.27, TB[1] - 0.2];
const label = (lines, w, h, bg) => { const c = document.createElement('canvas'); c.width = 512; c.height = 512 * h / w; const x = c.getContext('2d'); x.fillStyle = bg; x.fillRect(0, 0, 512, c.height); x.textAlign = 'center'; x.textBaseline = 'middle'; lines.forEach(([s, fs, y, col]) => { x.font = `${fs}px Lilita`; x.fillStyle = col; x.fillText(s, 256, y * c.height); }); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshToonMaterial({ map: t, gradientMap: grad })); };
const sign = new THREE.Group(); G.add(sign); { mesh(new RoundedBoxGeometry(6.6, 4, 0.4, 3, 0.2), wood, [0, 5.6, 0], sign); mesh(new THREE.CylinderGeometry(0.18, 0.18, 5, 8), woodD, [0, 2.3, -0.1], sign); const p = label([['CHICKEN', 150, 0.34, '#d8342c'], ['PLEASE', 118, 0.76, '#3a2a30']], 6.1, 3.5, '#fff6dd'); p.position.set(0, 5.6, 0.23); sign.add(p); }

// ---------- particles ----------
//@@POOLS
const SHELL = [C('#fff1dc'), C('#ffffff'), C('#e8c9a0')], FEATH = [C('#ffffff'), C('#f4efe4')];
const PH = [28.2, 26.5, 26.5, 24.8, 24.8, 24.8, 23.1, 23.1, 23.1, 23.1];
const PINS = [[28, 0], [24.5, -3], [24.5, 3], [21, -6], [21, 0], [21, 6], [17.5, -9], [17.5, -3], [17.5, 3], [17.5, 9]];
const pinHit = p => T_ROLL + (150 - (p[0] + ER[0])) / 45;
const T_STRIKE = pinHit(PINS[0]);
const BURSTS = [[T_LAND, [0, 0.5, -62], 120, 34, 22, 0.8, DCOL, 1.3], [T_LAND, [0, 30, -62], 40, 26, 14, 0.7, FEATH, 1.4], [T_PECK, [-4, 0.5, 13], 70, 16, 16, 0.5, DCOL, 1.0], [T_SIT, [150, 4, 0], 70, 22, 14, 0.6, [C('#a8703c'), C('#7a4b2a'), C('#d8342c')], 1.2], [T_SIT, [150, 22, 0], 30, 22, 12, 0.6, FEATH, 1.3], [T_LAY, [150, 20, 0], 40, 20, 18, 0.6, FEATH, 1.3], [T_STRIKE, [24, 4, 0], 60, 20, 18, 0.5, DCOL, 1.0], [T_HATCH, [-2, 14, 0], 80, 16, 22, 0.7, SHELL, 1.4], [T_CRACK2, [PAN()[0], PAN()[1] + 0.5, PAN()[2]], 20, 2.5, 3, 0.09, SHELL, 0.8], [T_BUMP + 0.3, [8, 1, 46], 20, 8, 6, 0.4, DCOL, 0.8]];
const PUFFS = [[T_LAND, [0, 0, -62], 30, 36, 6, '#e8d4b0'], [T_PECK, [-4, 0, 13], 18, 6, 2.6, '#e8d4b0'], [T_SIT, [150, 1, 0], 26, 26, 5, '#e8d4b0'], [T_STRIKE, [24, 0, 0], 20, 12, 3, '#e8d4b0'], [T_BUMP + 0.3, [8.5, 0, 46], 12, 4, 1.6, '#e8d4b0']];

// ---------- crowd ----------
const cr = mulberry(7); const CR_ = (a, b) => a + (b - a) * cr();
const TSL = D.trees.map(t => { const [x, z] = P(...t); return [x * U.x + z * U.z, x * A.x + z * A.z]; });
const inField = (s, l, m = 1) => { const p = SL(s, l); const [x0, z0] = P(D.field[0], D.field[1]), [x1, z1] = P(D.field[2], D.field[3]); return p.x > x0 - m && p.x < x1 + m && p.z > z0 - m && p.z < z1 + m; };
const free = (s, l) => HSL.every((h, k) => Math.hypot(s - h[0], l - h[1]) > 8.6) && TSL.every(h => Math.hypot(s - h[0], l - h[1]) > 3.6) && !inField(s, l, 2) && !(Math.abs(s) < 21 && l > 8 && l < 42) && Math.hypot(s + 72, l - 48) > 14 && !(l > 38 && l < 54 && Math.abs(s) < 40);
const CW = [], CROWD = []; for (let i = 0; i < N; i++) if (!SPECIAL.includes(i)) CROWD.push(i);
CROWD.forEach((i, k) => { const c = CW[i] = { k, ph: CR_(0, 9) }; let g = 0; do { c.a = k < 64 ? [CR_(-44, 44), CR_(-28, 50)] : [CR_(-80, 80), CR_(-30, 85)]; g++; } while ((!free(...c.a) || CROWD.slice(0, k).some(j => Math.hypot(CW[j].a[0] - c.a[0], CW[j].a[1] - c.a[1]) < 4)) && g < 500);
  c.b = c.a; for (let j = 0; j < 30; j++) { const b = [c.a[0] + CR_(-14, 14), c.a[1] + CR_(-14, 14)]; let ok = true; for (let q = 1; q <= 6; q++) if (!free(lerp(c.a[0], b[0], q / 6), lerp(c.a[1], b[1], q / 6))) ok = false; if (ok) { c.b = b; break; } }
  c.run = [-26 + (k % 9) * 6.5 + CR_(-1.4, 1.4), -22 + Math.floor(k / 9) * 6 + CR_(-1.5, 1.5), CR_(15, 20)]; c.fly = [CR_(-0.5, 0.5), CR_(0.8, 1.3), CR_(-1, 1)]; });
const base = () => ({ s: 0, l: 0, y: 0, h: FW(Math.PI / 2), w: 0, sp: 0, rx: 0, rz: 0, fk: null, pose: null, bub: null, vis: true, sit: false });
const face0 = (o, s = 0, l = 0) => { o.h = FW(Math.atan2(l - o.l, s - o.s)); };
const walkAt = (c, t) => { const L = Math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]); if (L < 1) return { s: c.a[0], l: c.a[1], h: c.ph, sp: 0 }; const T = L / 3.6, per = 2 * (T + 1.2), q = (t + c.ph * 3) % per, fwd = q < per / 2, k = clamp((fwd ? q : q - per / 2) / T, 0, 1), a = fwd ? c.a : c.b, b = fwd ? c.b : c.a; return { s: lerp(a[0], b[0], k), l: lerp(a[1], b[1], k), h: Math.atan2(b[1] - a[1], b[0] - a[0]), sp: k < 1 ? 3.6 : 0 }; };
function crowd(i, t) {
  const c = CW[i], o = base(), k = c.k, bl = (t + c.ph) % 3.3 < 0.13; [o.s, o.l] = c.a;
  if (t < T_HAND) { const q = walkAt(c, t); o.s = q.s; o.l = q.l; o.h = FW(q.h); o.sp = q.sp; o.w = t * 6.5; return o; }
  if (t < 18.0) { face0(o, 0, -62); o.look = 1; o.fk = t < T_LAND ? (bl ? 'blink' : 'blank') : 'scared'; if (t > T_LAND) { const x = t - T_LAND; o.y = Math.max(0, Math.sin(x * 9)) * 3.2 * Math.exp(-x * 4); if (k % 3 === 0) o.pose = 'panic'; } else if (t > 14.5 && k % 4 === 0) { o.bub = '!'; o.bt = t - 14.5; } return o; }
  if (t < 19.8 && k < 63) { const x = t - 18.0; o.s = c.run[0] * (1 + x * 0.12) + Math.sin(t * 5 + c.ph) * 0.8; o.l = c.run[1] + x * c.run[2]; o.h = FW(Math.PI / 2 + Math.sin(t * 5 + c.ph) * 0.2); o.sp = 14; o.w = t * 19 + c.ph; o.pose = k % 4 ? 'panic' : null; o.fk = 'scared'; return o; }
  if (t < 27.2) { face0(o, -4, -28); o.look = 0.6; o.fk = bl ? 'blink' : t > 24.3 && t < 25 ? 'scared' : 'blank'; if (Math.abs(o.s + 4) < 28 && o.l < 4) o.vis = false; if (Math.abs(o.s + 4) < 13 && o.l < 34) o.vis = false; return o; }
  if (t < T_ROLL) { face0(o, 150, 0); o.fk = bl ? 'blink' : 'calm'; return o; }
  if (t < 41.8 && k < 10) { const p = PINS[k], th = pinHit(p); o.s = p[0]; o.l = p[1]; if (t < th) { o.h = FW(0); o.fk = t < 38.9 ? (bl ? 'blink' : 'blank') : 'scared'; if (t > 39.25) { o.pose = 'panic'; o.s += Math.sin(t * 50 + k) * 0.1; } return o; }
    const f = c.fly, x = Math.min(t - th, 44 * f[1] / 24), down = t - th >= 44 * f[1] / 24; o.s = p[0] - 30 * x * f[1]; o.l = p[1] + (p[1] * 1.4 + f[0] * 12) * x * 1.8; o.y = 44 * x * f[1] - 24 * x * x; o.rx = x * 9 * (1 + f[2]); o.rz = x * 7 * f[2]; o.pose = 'panic'; o.fk = 'swirl'; if (down) { o.y = 0; o.rx = -1.45; o.rz = 0; o.pose = 'flat'; } return o; }
  if (t < 41.8) { face0(o, 150, 0); o.fk = 'scared'; if (o.s > -16 && Math.abs(o.l) < 18) o.vis = false; return o; }
  if (t < 55.4) { face0(o, E0[0], E0[1]); o.look = t > T_HATCH ? 0.5 : 0.1; o.fk = bl ? 'blink' : t > T_HATCH && t < 50 ? 'scared' : t > 50.2 ? 'happy' : 'blank'; if (Math.hypot(o.s - E0[0], o.l - E0[1]) < 17 || k < 10) o.vis = false; if (t > 50.2 && k % 5 === 0) { o.bub = 'heart'; o.bt = t - 50.4 - k * 0.01; } return o; }
  if (t < 60.5) { face0(o, 0, 46); o.fk = bl ? 'blink' : k % 2 ? 'happy' : 'calm'; if (Math.abs(o.l - 46) < 10 && Math.abs(o.s) < 40) o.vis = false; return o; }
  face0(o, 3, 24); o.fk = bl ? 'blink' : t > 66.6 ? 'happy' : 'calm'; if (Math.hypot(o.s + 1, o.l - 9) < 12 || k < 10) o.vis = false; return o;
}
// ---------- heroes ----------
function bob(t) {
  const o = base(), bl = t % 2.7 < 0.12; o.s = 0; o.l = 23; o.h = FW(1.1); o.fk = bl ? 'blink' : 'calm';
  if (t < 10.6) { o.sit = true; o.y = 0.9; o.h = FW(0.75); o.pose = 'hold1'; o.fk = bl ? 'blink' : 'happy'; if (t > 7.5) { o.fk = t < 8.8 ? 'blank' : t < 9.6 ? (bl ? 'blink' : 'sad') : 'sad'; o.pose = t > 8.8 ? null : 'hold1'; o.look = t > 9.6 ? 0.4 : 0; } return o; }
  if (t < T_LAND) { o.l = 24; o.h = FW(Math.PI / 2 - 0.12); o.look = t < 12.9 ? 0.75 * ss(10.8, 11.3, t) : 1; o.pose = 'signup'; o.fk = bl ? 'blink' : t < 12.9 ? 'sad' : t < 14.2 ? 'happy' : 'star'; return o; }
  if (t < 18.0) { o.l = 27; o.s = -1; o.h = FW(Math.PI / 2); o.pose = 'signup'; const x = t - T_LAND; o.y = Math.max(0, Math.sin(x * 10)) * 3 * Math.exp(-x * 4); o.fk = t < 16.9 ? 'scared' : bl ? 'blink' : 'blank'; o.look = 0.8; return o; }
  if (t < 19.8) { const x = t - 18.0; o.s = -2; o.l = 12 + x * 15; o.sp = 14; o.w = t * 19; o.pose = 'panic'; o.fk = 'scared'; return o; }
  if (t < 27.2) { o.s = -16; o.l = 28; face0(o, 0, 20); o.fk = t > 24.3 ? 'scared' : 'blank'; if (t > 24.3) o.pose = 'panic'; return o; }
  if (t < 41.8) { o.vis = false; return o; }
  if (t < 50.2) { o.s = -6; o.l = 14; face0(o, E0[0], E0[1]); o.pose = t < T_HATCH ? 'hold1' : 'panic'; o.look = 0.3 + (t > T_HATCH ? 0.4 : 0); o.fk = bl ? 'blink' : t < 43.2 ? 'blank' : t < 45.2 ? 'sad' : 'scared'; const x = t - T_HATCH; if (x > 0) { o.y = Math.max(0, Math.sin(x * 10)) * 2.6 * Math.exp(-x * 4); if (x > 1.2) { o.pose = null; o.fk = bl ? 'blink' : 'blank'; } } return o; }
  if (t < 55.4) { o.s = -6; o.l = 14; face0(o, E0[0], E0[1]); o.fk = t < 52.8 ? (bl ? 'blink' : 'blank') : 'blank'; o.look = 0.5; const p = t - 50.2; o.s += Math.sin(t * 6) * 0.25; o.rz = 0.08 * Math.sin(t * 6); if (t > 52.8) { o.h = FW(Math.PI / 2); o.look = 0; } return o; }
  if (t < 58.3) { const x = Math.min(t, T_BUMP) - 55.4; o.s = -14 + x * 8; o.l = 46; o.h = FW(0); o.sp = t < T_BUMP ? 3.6 : 0; o.w = t * 8; o.fk = bl ? 'blink' : 'blank'; if (t > T_BUMP + 0.3) { const q = t - T_BUMP - 0.3; o.rx = Math.min(1.5, q * 7); o.s += Math.min(1.2, q * 5); o.fk = 'swirl'; o.pose = 'flat'; } return o; }
  if (t < 60.5) { o.s = 4.8; o.l = 47.5; o.h = FW(0); o.rx = 1.5; o.pose = 'flat'; o.fk = 'sad'; return o; }
  o.sit = true; o.y = 0.9; o.h = FW(0.75); o.fk = bl ? 'blink' : t < 61.6 ? 'blank' : 'star'; o.look = t < T_REL ? 0.9 : 0.2; o.pose = t > T_REL ? 'hold1' : null;
  if (t > 63.2) { o.pose = t < T_CRACK2 ? 'crack' : null; o.fk = t < T_CRACK2 ? 'happy' : t < 65.3 ? 'blank' : 'scared'; o.look = 0.1; }
  if (t > 66.6) { o.fk = bl ? 'blink' : 'blank'; o.pose = null; } return o;
}
const PEG = [0, 18];  // peck spot (s, l) is 0,16; Tim stands just behind it
function tim(t) {
  const o = base(), bl = (t + 1.3) % 2.7 < 0.12; o.s = -8.5; o.l = 25; o.h = FW(0.5); o.fk = bl ? 'blink' : 'calm';
  if (t < 10.6) { if (t > 5 && t < 7) { o.pose = 'wave'; o.fk = 'happy'; } if (t > 8.8) { o.fk = 'laugh'; o.pose = 'belly'; } return o; }
  if (t < T_LAND) { o.s = -7.5; o.l = 22; o.h = FW(1.0); o.look = 0.8; o.fk = t > 14.2 ? 'star' : 'happy'; return o; }
  if (t < 18.0) { o.s = 8; o.l = 22; o.h = FW(Math.PI / 2 + 0.2); o.fk = 'scared'; o.look = 1; const x = t - T_LAND; o.y = Math.max(0, Math.sin(x * 10)) * 3.6 * Math.exp(-x * 4); o.pose = 'panic'; return o; }
  if (t < 19.8) { const x = t - 18.0; o.s = 6; o.l = 4 + x * 15.5; o.sp = 14; o.w = t * 19 + 2; o.pose = 'panic'; o.fk = 'scared'; const tr = t - 18.9; if (tr > 0) { o.rx = Math.min(1.45, tr * 6); o.l = 4 + 0.9 * 15.5 + (1 - Math.exp(-tr * 5)) * 4; o.sp = 0; o.y = 0; o.fk = 'swirl'; } return o; }
  if (t < T_PECK) { o.s = -4; o.l = 21; face0(o, 0, -28); o.look = 0.9; o.fk = t < 21.0 ? (bl ? 'blink' : 'calm') : t < 22.6 ? 'blank' : 'scared'; if (t > 22.6) o.s += Math.sin(t * 60) * 0.1; if (t > 21.6 && t < 22.6) { o.bub = '?'; o.bt = t - 21.6; } return o; }
  if (t < 27.2) { const x = t - T_PECK; o.s = -4; o.l = 21 + Math.min(1, x * 1.2) * 3; o.h = FW(Math.PI / 2); o.y = x < 0.9 ? 9 * Math.sin(x / 0.9 * Math.PI) : 0; o.rx = x < 0.9 ? -x * 7 : -1.45; o.rx = Math.max(-1.45 - 6.28, o.rx); if (x >= 0.9) o.rx = -1.45; o.pose = x < 0.9 ? 'panic' : 'flat'; o.fk = t < 26.1 ? 'swirl' : 'happy'; if (t > 26.1) o.pose = 'wave'; return o; }
  if (t < 41.8) { o.vis = false; return o; }
  if (t < 55.4) { o.s = -16; o.l = 12; face0(o, E0[0], E0[1]); o.fk = bl ? 'blink' : t < T_HATCH ? 'blank' : t < 50.2 ? 'scared' : t > 52.8 ? 'laugh' : 'happy'; if (t > 52.8) o.pose = 'belly'; return o; }
  if (t < 60.5) { o.s = 26; o.l = 50; face0(o, 10, 46); o.fk = 'laugh'; o.pose = 'belly'; if (t < 58.3) o.vis = false; return o; }
  o.s = -8.5; o.l = 25; o.h = FW(0.4); o.fk = t > 65.3 ? 'laugh' : bl ? 'blink' : 'happy'; if (t > 65.3) o.pose = 'belly'; return o;
}
function mike(t) { const o = base(), bl = t % 3 < 0.12; if (t < 27.2 || t >= 41.8) { o.vis = false; return o; }
  o.s = 140; o.l = 14; face0(o, 150, 0); o.fk = bl ? 'blink' : 'happy'; if (t < 30.4) { o.pose = 'wave'; o.h = FW(Math.PI / 2 - 0.4); return o; }
  if (t < T_SIT) { o.fk = 'scared'; o.look = 0.9; o.pose = t > 31.2 ? 'panic' : null; face0(o, 128, -6); return o; }
  if (t < T_LAY) { o.s = 136; o.l = 17; face0(o, 150, 0); o.fk = bl ? 'blink' : 'sad'; o.look = 0.4; if (t > 32.6) { o.bub = '?'; o.bt = t - 32.6; } return o; }
  o.s = 136; o.l = 17; face0(o, 150, 0); o.fk = 'scared'; o.look = 0.5; if (t > 36.4) o.pose = 'panic'; return o; }
function state(i, t) { return i === BOBI ? bob(t) : i === TIMI ? tim(t) : i === MIKEI ? mike(t) : crowd(i, t); }
function sheepAt(j, t) { const SHP = [[-66, 22], [64, 40], [-60, 2], [12, 64], [-12, 66], [-50, 64], [48, 62], [-70, 40], [70, 58], [30, 70], [-30, 72], [0, 76]]; const [s, l] = SHP[j]; const o = { s, l, y: 0, h: HR[j + 5] * 6, rx: 0, rz: 0, vis: true, chew: 1 };
  if (t >= T_LAND && t < 19.8) { o.chew = 0; o.h = Math.atan2(-62 - l, -s); o.y = Math.abs(Math.sin(t * 9 + j)) * 1.5; o.leg = 1; } return o; }
// ---------- houses ----------
function houseAt(k, t) {
  const [s, l] = HSL[k], o = { s, l, y: 0, ry: null, rx: 0, rz: 0, sq: 1, vis: true, sc: 1 };
  if (k === MH) { if (t > T_SIT) { const x = t - T_SIT; o.sq = lerp(1, 0.2, ss(0, 0.12, x)) + 0.05 * Math.exp(-x * 5) * Math.sin(x * 20); } else if (t > 30.4) o.rz = 0.02 * Math.sin(t * 30) * ss(31.0, 31.5, t); return o; }
  if (t >= T_LAND && t < 17.3) { const x = t - T_LAND; o.y = Math.max(0, Math.sin(x * 11)) * 2.2 * Math.exp(-x * 5); }
  return o;
}
//@@TEXT

// ---------- shots ----------
let FOCUS = V3(0, 0, 0), shakeAmt = 0;
const cam = (pos, look, fov = 38) => { if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); } camera.position.copy(pos); camera.lookAt(look); FOCUS.copy(look); };
const SHOTS = [1.75, 3.3, 4.0, 5.0, 7.4, 10.6, 12.9, 16.0, 18.0, 19.8, 22.6, 24.3, 27.2, 30.4, 32.0, 35.0, 37.3, 39.0, 40.2, 41.8, 44.4, 47.2, 50.2, 52.8, 55.4, 58.3, 60.5, 63.2, 65.3, 66.6];
const shotN = t => { const i = SHOTS.findIndex(x => t < x); return i < 0 ? SHOTS.length : i; };
function shot(t, st) {
  const n = shotN(t), a = n ? SHOTS[n - 1] : 0, b = SHOTS[n] ?? TOTAL, k = (t - a) / (b - a);
  switch (n) {
    case 0: return cam(SL(lerp(-14, -11, k), 0, 6), SL(40, 0, 10), 58);
    case 1: return cam(SL(-2, 3, 4), SL(40, 0, 11), 66);
    case 3: return cam(SL(lerp(-46, -36, k), lerp(170, 140, k), lerp(110, 84, k)), SL(0, 6, 0));
    case 4: return cam(SL(lerp(-1, -2, k), lerp(74, 69, k), 12), SL(-2.2, 24, 6));
    case 5: return cam(SL(lerp(7.5, 6.5, k), lerp(41, 39, k), 8.5), SL(2.4, 23.5, 3.4), 38);
    case 6: return cam(SL(-2.5, lerp(72, 67, k), 11), SL(-2.6, 24, 8.4), 38);
    case 7: return cam(SL(0, 104, lerp(30, 26, k)), SL(0, -60, lerp(76, 70, k)), 56);
    case 8: return cam(SL(lerp(3, 1, k), lerp(74, 68, k), 8), SL(-0.5, -40, lerp(36, 34, k)), 56);
    case 9: return cam(SL(0, lerp(92, 96, k), 26), SL(0, -10, 27), 56);
    case 10: return cam(SL(lerp(-1, -2, k), lerp(52, 49, k), 4), SL(-4, -20, 25), 70);
    case 11: return cam(SL(lerp(2.5, 2, k), lerp(9, 10, k), 5), SL(-4, 21, 5.5), 42);
    case 12: return cam(SL(lerp(24, 22, k), lerp(58, 55, k), 18), SL(-6, 12, 10), 56);
    case 13: return cam(SL(lerp(120, 122, k), lerp(136, 128, k), 52), SL(130, -4, 22), 50);
    case 14: return cam(SL(137, 36, 4), SL(146, 0, 22), 64);
    case 15: return cam(SL(lerp(142, 141, k), lerp(114, 108, k), 36), SL(146, 4, 24), 50);
    case 16: return cam(SL(146, 104, 36), SL(149, -12, 26), 50);
    case 17: { const s = rollS(t); return cam(SL(s + 10, 64, 16), SL(s - 6, 0, 10), 50); }
    case 18: return cam(SL(-12, 0, 6), SL(40, 0, 10), 58);
    case 19: return cam(SL(lerp(-4, -6, k), lerp(72, 76, k), 22), SL(6, 0, 11), 54);
    case 20: return cam(SL(lerp(-26, -27, k), lerp(-8, -9, k), 9), SL(-5, 10, 8), 48);
    case 21: return cam(SL(lerp(4, 3, k), lerp(46, 42, k), 12), SL(-2, 0, 12), 42);
    case 22: return cam(SL(-4, 62, 16), SL(-2, 0, 19), 50);
    case 23: return cam(SL(-34, 30, 9), SL(-5, 9, 9), 50);
    case 24: return cam(SL(lerp(-8, -7.5, k), lerp(36, 34, k), 8), SL(-6, 12, 10.5), 44);
    case 25: { const s = bob(t).s; return cam(SL(s - 7, 100, 14), SL(s - 8, 46, 6), 46); }
    case 26: return cam(SL(lerp(7, 6, k), lerp(82, 78, k), 12), SL(3, 46, 5), 44);
    case 27: return cam(SL(9, lerp(41, 40, k), 6), SL(3, 24, 8), 50);
    case 28: return cam(SL(4.6, lerp(32, 31, k), 5.2), SL(3, 24, 2.8), 38);
    case 29: return cam(SL(8, 30.5, 4), SL(1.8, 23.6, 3.4), 44);
    default: { const e = ss(0.0, 0.4, k); return cam(SL(lerp(4, 2, e), lerp(46, 56, e), lerp(7, 12, e)), SL(1, 18, lerp(6, 10, e)), 46); }
  }
}
// ---------- overlay ----------
const W_ = '#ffffff', Y_ = '#ffd84a', O_ = '#ff9a4a', R_ = '#ff5a3a', B_ = '#7fc8ff', G_ = '#8ff05a', K_ = '#ff9ab8';
const CAP = [
  [0.1, 1.5, [['I gave a tiny village', W_, 84]]], [1.5, 3.2, [['ONE GIANT', W_, 104], ['CHICKEN', Y_, 140]]],
  [4.25, 5.6, [['So this is', W_, 80], ['BOB.', Y_, 120]]], [5.6, 7.3, [['He just wants', W_, 80], ['an EGG', Y_, 130]]],
  [7.55, 8.8, [["He's got a PAN.", W_, 92]]], [8.8, 9.7, [["He's got TOAST.", O_, 92]]], [9.7, 10.55, [['NO EGG.', R_, 130]]],
  [10.85, 13.0, [['So Bob asked me', W_, 80], ['for a CHICKEN', Y_, 110]]], [13.45, 15.6, [['And look...', W_, 80], ['I found a CHICKEN', Y_, 96]]],
  [16.35, 17.85, [["She's a", W_, 88], ['BIG GIRL.', O_, 136]]], [18.15, 19.5, [['EVERYBODY', W_, 108], ['RAN!', R_, 144]]],
  [19.85, 22.4, [['And she decided', W_, 82], ['Tim was a SEED', B_, 112]]], [22.65, 24.2, [['Tim.', B_, 110], ['RUN.', R_, 150]]],
  [24.95, 25.9, [['She MISSED.', W_, 112]]], [25.9, 27.1, [['Mostly.', B_, 130]]],
  [27.25, 30.2, [['Then she found the', W_, 76], ['COMFIEST SPOT', Y_, 106]]], [30.45, 31.9, [["MIKE'S", K_, 126], ['HOUSE.', W_, 116]]],
  [32.35, 34.8, [['Mike lives under', W_, 82], ['a CHICKEN now', Y_, 106]]], [35.05, 36.9, [['And then she', W_, 82], ['LAID AN EGG!', Y_, 116]]],
  [37.15, 38.3, [['It rolled.', W_, 104]]], [38.3, 39.3, [['DOWNHILL.', O_, 122]]], [39.3, 40.4, [['Right into', W_, 84], ['TOWN.', R_, 140]]], [40.65, 41.7, [['STRIKE.', Y_, 150]]],
  [41.95, 44.3, [['Bob just needed', W_, 80], ['a BIGGER PAN', Y_, 108]]], [44.55, 47.1, [['But then the egg', W_, 80], ['started to CRACK', O_, 104]]],
  [47.35, 48.6, [["That's not", W_, 84], ['BREAKFAST.', O_, 118]]], [48.6, 50.1, [["That's a", W_, 84], ['BABY.', Y_, 150]]],
  [50.35, 52.7, [['And it thinks Bob', W_, 80], ['is its MOM', K_, 124]]], [52.95, 55.3, [['Bob did NOT', W_, 92], ['sign up for this', W_, 88]]],
  [55.55, 58.2, [['Everywhere Bob went', W_, 76], ['BABY went too', Y_, 108]]], [58.45, 60.4, [['Even', W_, 92], ['NAP TIME.', B_, 128]]],
  [60.65, 63.1, [['So I gave Bob', W_, 84], ['one NORMAL egg', Y_, 104]]], [63.35, 65.2, [['He finally', W_, 86], ['CRACKED IT!', Y_, 122]]],
  [65.45, 66.5, [['Oh no.', W_, 140]]], [66.75, 69.9, [['Bob has', W_, 92], ['TWO KIDS now', K_, 118]]],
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
  if (t > 5.1 && t < 7.4) { nameTag('BOB', BOBI, st, t, 5.1, '#ffd84a', 7.2); if (t > 5.5) nameTag('TIM', TIMI, st, t, 5.5, '#7fc8ff'); }
  if (t > 27.6 && t < 30.4) nameTag('MIKE', MIKEI, st, t, 27.6, '#ff9ab8', 7);
  for (const [t0, t1, lines] of CAP) { if (t < t0 || t >= t1) continue; lines.forEach(([s, col, size], j) => { const k = (t - t0 - j * 0.12) / 0.25; if (k <= 0) return; const o = t > t1 - 0.12 ? Math.max(0, (t1 - t) / 0.12) : 1; octx.save(); octx.translate(SW / 2, [320, 410][j]); const sc = backOut(k) * o; octx.scale(sc, sc); shadowTxt(s, 0, 0, Math.round(size * 0.8), col); octx.restore(); }); }
  const fl = t > 3.1 && t < COLD ? (t - 3.1) / 0.2 : 0; if (fl > 0) { octx.fillStyle = `rgba(255,250,240,${fl})`; octx.fillRect(0, 0, SW, SH); }
}

// ---------- update ----------
let HV = null; const _o = new THREE.Object3D(), PIV = V3(0, 2.4, 0);
function update(t, vt) {
  shakeAmt = 0; const quake = (t0, amp, dur) => { const a = t - t0; if (a >= 0 && a < dur) shakeAmt = Math.max(shakeAmt, amp * (1 - a / dur)); };
  quake(T_LAND, 2.4, 0.9); quake(T_PECK, 1.2, 0.5); quake(T_SIT, 1.0, 0.5); quake(T_STRIKE, 0.8, 0.4); quake(T_HATCH, 0.6, 0.3); if (t > 37.3 && t < 41.3) shakeAmt = Math.max(shakeAmt, 0.12);
  const n = shotN(vt); scene.background.copy(C('#8fd3ff')); scene.fog.color.copy(scene.background); sun.intensity = 2.4; hemi.intensity = 1.6;
  setHen(hen(t), t); HEN.updateMatrixWorld(true);
  const eo = egg(t); setEgg(EGG, eo, ER);
  setChick(CK, chick(t)); setChick(CK2, chick2(t));
  houses.forEach((h, k) => { const q = houseAt(k, t); h.vis = q.vis; h.outer.visible = q.vis; h.outer.rotation.order = 'YXZ'; h.outer.position.copy(SL(q.s, q.l, q.y)); if (h.ry0 === undefined) h.ry0 = h.outer.rotation.y; h.outer.rotation.set(q.rx, q.ry === null ? h.ry0 : YAW + q.ry, q.rz); h.outer.scale.set(q.sc / Math.sqrt(q.sq), q.sc * q.sq, q.sc / Math.sqrt(q.sq)); h.q = q; h.boards.visible = h.eyes.visible = false; h.smoke.forEach((sm, j) => { const ph = (t * 0.45 + j / 3 + k * 0.17) % 1; sm.visible = k % 2 === 0 && !(k === MH && t > T_SIT); sm.position.set(h.chimney.x + Math.sin(ph * 6 + k) * 0.6, h.chimney.y + 1.8 + ph * 5, h.chimney.z); sm.scale.setScalar(0.6 + ph * 1.2); sm.material.opacity = 0.6 * (1 - ph); }); });
  // props
  const bo = bob(t), atTable = t < 10.6 || t >= 60.5;
  table.visible = true; toast.visible = atTable;
  if (t >= 41.8 && t < T_HATCH + 1.2) { const a = Math.atan2(E0[1] - bo.l, E0[0] - bo.s); panG.position.set(bo.s + Math.cos(a) * 1.3, bo.y + 2.5, bo.l + Math.sin(a) * 1.3); panG.rotation.set(0, Math.PI / 2 - a + Math.PI / 2, 0); panG.visible = true; }
  else { panG.visible = atTable || t >= 10.6; const p = PAN(); panG.position.set(p[0], p[1], p[2]); panG.rotation.set(0, 0.6, 0); if (t >= 10.6 && t < 60.5) panG.visible = !(t >= 41.8 && t < 55.4); }
  // tiny egg: held by the god hand, then in the pan
  const p = PAN(); const e2 = { vis: t >= 60.5, s: p[0], l: p[2], y: p[1] + 0.55, rx: 0, rz: 0, sc: 1, crack: 0, top: null, bot: true };
  if (t < T_REL) { e2.y = p[1] + 0.55 + lerp(40, 1.2, ss(60.5, 61.9, t)); } else if (t < T_REL + 0.4) { const x = t - T_REL; e2.y = p[1] + 0.55 + Math.max(0, 1.2 - 12 * x * x) + 0.25 * Math.abs(Math.sin(x * 18)) * Math.exp(-x * 8); }
  if (t > 63.2 && t < T_CRACK2) e2.rz = 0.12 * Math.sin(t * 22); if (t > 63.8 && t < T_CRACK2) e2.crack = ss(63.8, T_CRACK2, t);
  if (t >= T_CRACK2) { const x = t - T_CRACK2; e2.top = x < 1.2 ? [p[0] + 1.5 * x, p[1] + 0.55 + 4 * x - 5 * x * x, p[2] + 0.4 * x, x * 6] : null; e2.opened = true; if (!e2.top) e2.top = null; }
  setEgg(EGG2, e2, [0.42, 0.55]); if (t >= T_CRACK2 && !e2.top) EGG2.top.visible = false;
  sign.visible = t >= 10.6 && t < 18.0; if (sign.visible) { sign.position.set(bo.s + 0.2, bo.y + 3.4, bo.l + 1.1); sign.rotation.set(0, 0.04, t < 12.9 ? Math.sin(t * 8) * 0.07 : 0.05); if (t > T_LAND) { sign.position.set(bo.s - 4.6, 0, bo.l); sign.rotation.set(0, 0.04, 0.5 * ss(T_LAND, T_LAND + 0.3, t)); } }
  hand.visible = (t >= T_HAND && t < 16.4) || (t >= 60.5 && t < 63.2); if (hand.visible) { hand.scale.setScalar(1.5); hand.rotation.set(0, 0.3, 0); if (t < 17) { const h = hen(Math.min(t, T_DROP)); const up = t > T_DROP ? (t - T_DROP) * 140 : 0; hand.position.set(h.s + 2, h.y + 56 + up, h.l - 12); fingers.forEach(({ pv, p2 }, i) => { if (i && i < 4) { pv.rotation.x = t > T_DROP ? 0.5 : 0.9; p2.rotation.x = t > T_DROP ? 0.4 : 1.3; } }); }
    else { hand.scale.setScalar(0.32); hand.rotation.set(0, 0.2, 0); const up = t < T_REL ? 0 : (t - T_REL) * 60; hand.position.set(p[0] - 0.2, e2.y + 3.0 + up + (t < T_REL ? 0 : -0.6), p[2] - 0.3); fingers.forEach(({ pv, p2 }, i) => { pv.rotation.x = t < T_REL ? 0.6 : 0.2; p2.rotation.x = t < T_REL ? 0.7 : 0.2; }); } }
  SHEEP.forEach((S, j) => { const q = sheepAt(j, t); S.q = q; S.g.visible = q.vis; if (!q.vis) return; S.g.rotation.order = 'YXZ'; S.g.rotation.set(0, Math.PI / 2 - q.h, 0); S.g.position.set(q.s, q.y, q.l); S.hd.rotation.x = q.chew ? 0.35 + Math.sin(t * 9 + j) * 0.08 : Math.sin(t * 2 + j) * 0.12; S.lg.forEach((p, i) => p.rotation.x = q.leg ? Math.sin(t * 14 + i * 1.7 + j) * 0.6 : 0); });
  // particles
  let ci = 0, di = 0; BURSTS.forEach(([t0, p0, n_, v, up, size, cols, life, wat], bi) => { const a = t - t0; if (a < 0 || a > life) return; const p = SL(p0[0], p0[2], p0[1]), fl = wat ? -8.6 : 0.2; for (let j = 0; j < n_; j++) { if ((wat ? di : ci) >= CRN) break; const h1 = HR[(j * 3 + bi * 97) % 3999], h2 = HR[(j * 3 + 1 + bi * 97) % 3999], an = HR[(j * 3 + 2 + bi * 97) % 3999] * 6.283; const r = v * (0.1 + 1.2 * h1) * a, y = p.y + up * (0.2 + 1.1 * h2) * a - 17 * a * a; _o.position.set(p.x + Math.cos(an) * r, Math.max(fl, y), p.z + Math.sin(an) * r); _o.rotation.set(a * 8 + j, a * 6, 0); _o.scale.setScalar(size * (0.6 + h2 * 0.8) * (a > life - 0.25 ? (life - a) / 0.25 : 1)); _o.updateMatrix(); const M = wat ? dropI : crumbI, q = wat ? di++ : ci++; M.setMatrixAt(q, _o.matrix); M.setColorAt(q, cols[j % cols.length]); } });
  let pi = 0; const puff = (s, y, l, r, o, col) => { if (pi >= puffs.length || r <= 0) return; const m = puffs[pi++]; m.visible = true; m.position.copy(SL(s, l, y)); m.scale.setScalar(r); m.material.opacity = o; m.material.color.set(col); };
  PUFFS.forEach(([t0, p, n_, r, s, col]) => { const a = t - t0; if (a < 0 || a > 1.2) return; for (let j = 0; j < n_; j++) { const an = j / n_ * 6.283 + 0.3, d = r * (0.4 + (1 - Math.exp(-a * 3.2)) * (0.8 + (j % 3) * 0.2)); puff(p[0] + Math.cos(an) * d, p[1] + 0.8 + a * (1.5 + j % 3) * 1.5, p[2] + Math.sin(an) * d * 0.8, s * (0.5 + a * 0.6) * (1 - ss(0.7, 1.2, a)), 0.9 * (1 - a / 1.2), col); } });
  if (t > 37.3 && t < 41.3) { const s = rollS(t); for (let j = 0; j < 4; j++) { const q = (t * 3 + j / 4) % 1; puff(s + 6 + q * 10, 0.5 + q * 2, (j % 2 ? -1 : 1) * (6 + q * 3), 2.2 * (1 - q), 0.7 * (1 - q), '#e8d4b0'); } }
  let si = 0; const spr = (p, s, tex, op = 1) => { if (si >= sprites.length) return; const m = sprites[si++]; m.visible = true; m.position.copy(p); m.scale.setScalar(s); m.material.opacity = op; if (m.material.map !== tex) { m.material.map = tex; m.material.needsUpdate = true; } };
  if (t > 50.2 && t < 55.4) for (let j = 0; j < 6; j++) { const q = (t * 0.6 + HR[j + 50]) % 1; spr(SL(-4 + (HR[j] - 0.5) * 12, 8, 14 + q * 14), 2.6 * Math.min(1, q * 5), BUB.heart, q > 0.75 ? (1 - q) * 4 : 1); }
  if (t > 66.6) for (let j = 0; j < 6; j++) { const q = (t * 0.6 + HR[j + 70]) % 1; spr(SL(1 + (HR[j + 3] - 0.5) * 10, 14, 10 + q * 12), 2.2 * Math.min(1, q * 5), BUB.heart, q > 0.75 ? (1 - q) * 4 : 1); }
  if (t > 58.3 && t < 60.5) for (let j = 0; j < 3; j++) { const q = (t * 0.5 + j / 3) % 1; spr(SL(0 + q * 3 + Math.sin(q * 7) * 1.2, 46, 17 + q * 8), 2 + q * 2.5, zTex, q > 0.8 ? (1 - q) * 5 : 1); }
  if (t > 24.6 && t < 26.1) for (let j = 0; j < 3; j++) { const a = t * 5 + j * 2.09; spr(SL(-4 + Math.cos(a) * 1.6, 25.5 + Math.sin(a) * 1.0, 1.6), 1.1, starTex); }
  if (t > 57.95 && t < 58.3) for (let j = 0; j < 3; j++) { const a = t * 6 + j * 2.09; spr(SL(9.2 + Math.cos(a) * 1.4, 46 + Math.sin(a) * 1.0, 2.0), 1.0, starTex); }
  for (let i = 0; i < N; i++) {
    const v = V[i], o = state(i, t); v.o = o; v.root.visible = o.vis !== false && !(HV && HV.has(i)); if (!v.root.visible) continue; v.root.rotation.order = 'YXZ'; v.root.rotation.set(o.rx || 0, Math.PI / 2 - o.h, o.rz || 0); const p = SL(o.s, o.l, o.y);
    if (o.rx || o.rz) { const c = PIV.clone().applyEuler(v.root.rotation); v.root.position.copy(p).add(PIV).sub(c); } else v.root.position.copy(p);
    const mv = o.sp > 1, ph = o.w, sit = o.sit;
    v.body.position.y = (mv ? Math.abs(Math.sin(ph)) * 0.5 : Math.sin(t * 2.2 + v.seed) * 0.04) - (sit ? 0.6 : 0); v.body.rotation.set(0, 0, 0); v.skinMat.color.copy(v.skin0); v.tunicMat.color.copy(v.tunic0);
    const [aL, aR] = v.arms; aL.rotation.set(0, 0, 0); aR.rotation.set(0, 0, 0); let hx = -0.32 - (o.look || 0) * 0.5, hz = o.hz || 0;
//@@POSES
    v.feet.forEach((ft, s) => { const lf = mv ? Math.max(0, Math.sin(ph + s * Math.PI)) * 0.6 : 0; ft.position.set((s ? 1 : -1) * 0.55, 0.3 + lf + (sit ? 0.15 : 0), 0.1 + (mv ? Math.sin(ph + s * Math.PI) * 0.45 : 0) + (sit ? 0.9 : 0)); });
    let fk = o.fk; if (!fk) fk = ((t + v.seed * 3) % 9 < 1.5 && !mv) ? 'happy' : ((t + v.blink) % 3.7 < 0.13 ? 'blink' : 'calm'); if (v.faceMat.map !== FACES[fk]) { v.faceMat.map = FACES[fk]; v.faceMat.needsUpdate = true; }
    v.head.rotation.set(hx, 0, hz);
    if (o.bub && o.bt > 0) { v.bub.visible = true; if (v.bub.material.map !== BUB[o.bub]) { v.bub.material.map = BUB[o.bub]; v.bub.material.needsUpdate = true; } const s = 2.6 * backOut(o.bt / 0.25); v.bub.scale.set(s, s, 1); v.bub.position.set(0.8, 7.3, 0); } else v.bub.visible = false;
  }
  for (const [M, n_] of [[crumbI, ci], [dropI, di]]) { for (let j = n_; j < CRN; j++) M.setMatrixAt(j, ZERO_M); M.instanceMatrix.needsUpdate = true; M.instanceColor.needsUpdate = true; }
  for (let j = pi; j < puffs.length; j++) puffs[j].visible = false; for (let j = si; j < sprites.length; j++) sprites[j].visible = false;
}
// What blocks the camera is decided ONCE per shot (sampled over the whole shot), so nothing can pop mid-shot.
const HID = {}; const NOHIDE = [3, 9, 19], KEEPH = { 13: [MH], 14: [MH], 15: [MH], 16: [MH] };
function hidden(n) {
  if (HID[n]) return HID[n]; const H = HID[n] = { h: new Set(), t: new Set(), v: new Set(), sh: new Set() }; const a = n ? SHOTS[n - 1] : 0, b = SHOTS[n] ?? TOTAL; const wide = NOHIDE.includes(n);
  for (let q = 0; q <= 10; q++) { const t = lerp(a, b - 0.02, q / 10), st = simTime(t); update(st, t); shot(t, st); camera.updateMatrixWorld(); const cp = camera.position.clone(), dir = V3(0, 0, 0); camera.getWorldDirection(dir); const FD = cp.distanceTo(FOCUS), tf = Math.tan(camera.fov * Math.PI / 360);
    const blocks = (p, r, frac, wd = 0.9) => { const v = p.clone().sub(cp), al = v.dot(dir); if (al < -r || al > FD * frac) return false; return v.sub(dir.clone().multiplyScalar(al)).length() < al * tf * wd + r; };
    houses.forEach((h, k) => { if ((KEEPH[n] || []).includes(k) || !h.vis) return; const p = h.outer.position.clone(); p.y += 4; if (p.distanceTo(cp) < 24 || (!wide && blocks(p, 6, 0.7, 0.6))) H.h.add(k); });
    window.TREEINST.forEach((T, k) => { const p = V3(T.x, 6, T.z); if (Math.hypot(T.x - cp.x, T.z - cp.z) < 24 && cp.y < 40 || (!wide && blocks(p, 3, 0.8, 0.7))) H.t.add(k); });
    V.forEach((v, i) => { if (SPECIAL.includes(i) || !v.root.visible || (CW[i] && CW[i].k < 10 && [0, 1, 17, 18, 19].includes(n))) return; const p = v.root.position.clone(); p.y += 3; if (p.distanceTo(cp) < (wide ? 13 : 30) || (!wide && blocks(p, 2.4, 0.85, 0.7))) H.v.add(i); });
    SHEEP.forEach((S, i) => { if (!S.q.vis) return; const p = SL(S.q.s, S.q.l, S.q.y + 2); if (p.distanceTo(cp) < 17 || (!wide && blocks(p, 2.4, 0.95, 0.8))) H.sh.add(i); }); }
  return H;
}
let curH = -1; const hideOccluders = (t, st) => { const n = shotN(t); if (!HID[n]) HV = null; const H = hidden(n); HV = H.v; update(st, t); shot(t, st); if (curH !== n) { curH = n; const dirty = new Set(); window.TREEINST.forEach((T, k) => { T.hidden = H.t.has(k); T.parts.forEach(([m, i, mx]) => { m.setMatrixAt(i, T.hidden ? ZERO_M : mx); dirty.add(m); }); }); dirty.forEach(m => m.instanceMatrix.needsUpdate = true); } H.h.forEach(k => houses[k].outer.visible = false); H.v.forEach(i => V[i].root.visible = false); H.sh.forEach(i => SHEEP[i].g.visible = false); };
//@@TAIL
