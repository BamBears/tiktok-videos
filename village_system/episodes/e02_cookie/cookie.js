import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const SW = 1080, SH = 1920, FPS = 30;
const D = await (await fetch('cookie.json')).json();
const font = new FontFace('Lilita', 'url(LilitaOne.ttf)');
await font.load(); document.fonts.add(font);

// ---------- helpers ----------
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const rnd = mulberry(42);
const R = (a, b) => a + (b - a) * rnd();
const HC = D.W / 2;
const P = (x, y) => [(x - HC) / 10, (y - HC) / 10];
const HS = D.W / 20; // island half size
const ss = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
const backOut = k => { k = Math.min(1, Math.max(0, k)); const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(SW, SH);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
const out = document.createElement('canvas'); out.width = SW; out.height = SH;
const octx = out.getContext('2d');
document.body.appendChild(out);

const scene = new THREE.Scene();
const DAY_SKY = new THREE.Color('#8fd3ff'), NIGHT_SKY = new THREE.Color('#141a3a');
scene.background = DAY_SKY.clone();
scene.fog = new THREE.Fog(DAY_SKY.clone(), 500, 1500);
const camera = new THREE.PerspectiveCamera(38, SW / SH, 1, 3000);

const tones = new Uint8Array([90, 150, 210, 255]);
const grad = new THREE.DataTexture(tones, 4, 1, THREE.RedFormat);
grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
const toon = (c, extra = {}) => new THREE.MeshToonMaterial(Object.assign({ color: c, gradientMap: grad }, extra));

const hemi = new THREE.HemisphereLight('#ffffff', '#6a8f5a', 1.6);
scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff4dd', 2.4);
sun.position.set(-100, 200, 120);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -HS - 8, right: HS + 8, top: HS + 8, bottom: -HS - 8, near: 10, far: 600 });
sun.shadow.bias = -0.0008;
sun.shadow.normalBias = 0.05;
scene.add(sun);

// ---------- island ----------
const water = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), toon('#3ea7f2'));
water.rotation.x = -Math.PI / 2; water.position.y = -9; water.receiveShadow = true; scene.add(water);
const foam = new THREE.Mesh(new RoundedBoxGeometry(2 * HS + 26, 0.4, 2 * HS + 26, 4, 14), new THREE.MeshBasicMaterial({ color: '#dff4ff', transparent: true, opacity: 0.7 }));
foam.position.y = -8.9; scene.add(foam);
const dirt = new THREE.Mesh(new RoundedBoxGeometry(2 * HS + 12, 16, 2 * HS + 12, 4, 6), toon('#8a5a36'));
dirt.position.y = -8.4; dirt.receiveShadow = true; scene.add(dirt);
const grass = new THREE.Mesh(new RoundedBoxGeometry(2 * HS + 13, 1.6, 2 * HS + 13, 4, 0.8), toon('#7fd35a'));
grass.position.y = -0.8; grass.receiveShadow = true; scene.add(grass);
// stones on cliff side
{
  const g = new THREE.DodecahedronGeometry(1, 0);
  const m = new THREE.InstancedMesh(g, toon('#a7a39c'), 300);
  const o = new THREE.Object3D();
  for (let i = 0; i < 300; i++) {
    const side = i % 4, s = R(-HS - 4, HS + 4);
    const y = R(-14, -3);
    const E = HS + 6.2; const pos = side === 0 ? [s, y, E] : side === 1 ? [s, y, -E] : side === 2 ? [E, y, s] : [-E, y, s];
    o.position.set(...pos); o.scale.setScalar(R(0.8, 2)); o.rotation.set(R(0, 3), R(0, 3), 0); o.updateMatrix();
    m.setMatrixAt(i, o.matrix);
  }
  scene.add(m);
}

const pathMat = toon('#e6c98f', { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
{
  const [fx, fz] = P(...D.fire);
  const plaza = new THREE.Mesh(new THREE.CircleGeometry(16, 40), pathMat);
  plaza.rotation.x = -Math.PI / 2; plaza.position.set(fx, 0.03, fz); plaza.receiveShadow = true; scene.add(plaza);
  for (const d of D.doors) {
    const [dx, dz] = P(...d);
    const dr = Math.hypot(dx - fx, dz - fz);
    const len = Math.max(4, Math.min(dr - 14, 30));
    const ux = (fx - dx) / dr, uz = (fz - dz) / dr;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(3.6, len), pathMat);
    m.rotation.set(-Math.PI / 2, 0, 0); m.receiveShadow = true;
    const grp = new THREE.Group(); grp.add(m);
    grp.position.set(dx + ux * len / 2, 0.025, dz + uz * len / 2);
    grp.rotation.y = Math.atan2(ux, uz);
    scene.add(grp);
  }
  for (const rad of [560, 850, 1120]) {
    const r = (rad - 100) / 10;
    const ring = new THREE.Mesh(new THREE.RingGeometry(r - 1.8, r + 1.8, 160), pathMat);
    ring.rotation.x = -Math.PI / 2; ring.position.set(fx, 0.02, fz); ring.receiveShadow = true; scene.add(ring);
  }
  for (let k = 0; k < 4; k++) {
    const a = k / 4 * Math.PI * 2 + 0.8;
    const L = 102;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(3.6, L - 16), pathMat);
    m.rotation.set(-Math.PI / 2, 0, 0); m.receiveShadow = true;
    const grp = new THREE.Group(); grp.add(m);
    grp.position.set(fx + Math.cos(a) * (L + 16) / 2, 0.02, fz + Math.sin(a) * (L + 16) / 2);
    grp.rotation.y = Math.atan2(Math.cos(a), Math.sin(a));
    scene.add(grp);
  }
}
// grass blades + flowers
const [pondX, pondZ] = P(D.pond[0], D.pond[1]); const pondRX = D.pond[2] / 10, pondRZ = D.pond[3] / 10;
const inPond = (x, z, m = 1) => ((x - pondX) / (pondRX + m)) ** 2 + ((z - pondZ) / (pondRZ + m)) ** 2 < 1;
{
  const n = 10000;
  const m = new THREE.InstancedMesh(new THREE.ConeGeometry(0.22, 1.1, 3), toon('#4fae3d'), n);
  const o = new THREE.Object3D();
  for (let i = 0; i < n; i++) {
    let x, z; do { x = R(-HS - 4, HS + 4); z = R(-HS - 4, HS + 4); } while (inPond(x, z, 2));
    o.position.set(x, 0.4, z); o.rotation.set(R(-0.3, 0.3), R(0, 3), R(-0.3, 0.3)); o.scale.setScalar(R(0.7, 1.3)); o.updateMatrix();
    m.setMatrixAt(i, o.matrix);
  }
  scene.add(m);
  const nf = 1800;
  const fm = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.35, 0), toon('#ffffff'), nf);
  const cols = ['#ffffff', '#ffd84a', '#ff7fb0', '#b49cff', '#ff6b5a'].map(c => new THREE.Color(c));
  for (let i = 0; i < nf; i++) {
    let x, z; do { x = R(-HS - 4, HS + 4); z = R(-HS - 4, HS + 4); } while (inPond(x, z, 2));
    o.position.set(x, 0.35, z); o.rotation.set(0, 0, 0); o.scale.setScalar(R(0.7, 1.2)); o.updateMatrix();
    fm.setMatrixAt(i, o.matrix); fm.setColorAt(i, cols[i % cols.length]);
  }
  scene.add(fm);
}
// pond
{
  const p = new THREE.Mesh(new THREE.CircleGeometry(1, 48), toon('#2f8fe0'));
  p.rotation.x = -Math.PI / 2; p.scale.set(pondRX, pondRZ, 1); p.position.set(pondX, 0.06, pondZ); scene.add(p);
  const p2 = new THREE.Mesh(new THREE.CircleGeometry(1, 48), toon('#56b6ff'));
  p2.rotation.x = -Math.PI / 2; p2.scale.set(pondRX * 0.8, pondRZ * 0.75, 1); p2.position.set(pondX + 1.5, 0.08, pondZ - 1); scene.add(p2);
  const n = 46;
  const m = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), toon('#b9b5ae'), n);
  const o = new THREE.Object3D();
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2;
    o.position.set(pondX + Math.cos(a) * (pondRX + 0.6), 0.2, pondZ + Math.sin(a) * (pondRZ + 0.6));
    o.scale.set(R(0.9, 1.5), R(0.5, 0.9), R(0.9, 1.5)); o.rotation.set(0, R(0, 3), 0); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
  }
  m.castShadow = true; scene.add(m);
  for (let i = 0; i < 6; i++) {
    const l = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 0.15, 12, 1, false, 0.3, 5.8), toon('#5cc04a'));
    l.position.set(pondX + R(-pondRX * 0.6, pondRX * 0.6), 0.12, pondZ + R(-pondRZ * 0.6, pondRZ * 0.6)); scene.add(l);
  }
}
// field
{
  const [x0, z0] = P(D.field[0], D.field[1]); const [x1, z1] = P(D.field[2], D.field[3]);
  const f = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), toon('#9b6a3f', { polygonOffset: true, polygonOffsetFactor: -1 }));
  f.rotation.x = -Math.PI / 2; f.position.set((x0 + x1) / 2, 0.05, (z0 + z1) / 2); f.receiveShadow = true; scene.add(f);
  const pts = [];
  for (let z = z0 + 1.5; z < z1 - 1; z += 2.4) for (let x = x0 + 1.2; x < x1 - 1; x += 1.6) pts.push([x, z]);
  const m = new THREE.InstancedMesh(new THREE.ConeGeometry(0.55, 1.8, 5), toon('#e9c64a'), pts.length);
  const o = new THREE.Object3D();
  pts.forEach((p, i) => { o.position.set(p[0], 0.9, p[1]); o.rotation.set(0, R(0, 3), 0); o.scale.setScalar(R(0.8, 1.15)); o.updateMatrix(); m.setMatrixAt(i, o.matrix); });
  m.castShadow = true; scene.add(m);
  // fence
  const posts = [];
  for (let x = x0; x <= x1 + 0.01; x += 3) { posts.push([x, z0]); posts.push([x, z1]); }
  for (let z = z0 + 3; z < z1; z += 3) { posts.push([x0, z]); posts.push([x1, z]); }
  const pm = new THREE.InstancedMesh(new THREE.BoxGeometry(0.4, 1.6, 0.4), toon('#c79a62'), posts.length);
  posts.forEach((p, i) => { o.position.set(p[0], 0.8, p[1]); o.rotation.set(0, 0, 0); o.scale.setScalar(1); o.updateMatrix(); pm.setMatrixAt(i, o.matrix); });
  pm.castShadow = true; scene.add(pm);
  const rails = [[ (x0 + x1) / 2, z0, x1 - x0, 0], [(x0 + x1) / 2, z1, x1 - x0, 0], [x0, (z0 + z1) / 2, z1 - z0, 1], [x1, (z0 + z1) / 2, z1 - z0, 1]];
  for (const r of rails) for (const h of [0.6, 1.2]) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(r[3] ? 0.2 : r[2], 0.2, r[3] ? r[2] : 0.2), toon('#c79a62'));
    b.position.set(r[0], h, r[1]); scene.add(b);
  }
}

// ---------- trees ----------
{
  const trees = D.trees;
  const n = trees.length;
  const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.55, 0.8, 3.2, 7), toon('#8b5a33'), n);
  const blob = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), toon('#ffffff'), n * 3);
  const cone = new THREE.InstancedMesh(new THREE.ConeGeometry(1, 1, 7), toon('#ffffff'), n * 3);
  const o = new THREE.Object3D();
  const greens = ['#3f9e45', '#55b84a', '#2f8a46', '#66c45a'].map(c => new THREE.Color(c));
  let bi = 0, ci = 0;
  window.TREEINST = []; const TREEINST = window.TREEINST;
  trees.forEach((tp, i) => {
    const [x, z] = P(...tp);
    const s = R(0.9, 1.35);
    o.position.set(x, 1.6 * s, z); o.rotation.set(0, R(0, 3), 0); o.scale.set(s, s, s); o.updateMatrix(); trunk.setMatrixAt(i, o.matrix);
    const TI = { x, z, parts: [[trunk, i, o.matrix.clone()]] }; TREEINST.push(TI);
    if (rnd() < 0.55) {
      for (let k = 0; k < 3; k++) {
        o.position.set(x + R(-1, 1) * s, (4.6 + k * 1.3) * s, z + R(-1, 1) * s);
        o.scale.setScalar((3.2 - k * 0.55) * s); o.rotation.set(R(0, 3), R(0, 3), 0); o.updateMatrix();
        blob.setMatrixAt(bi, o.matrix); blob.setColorAt(bi, greens[(i + k) % 4]); TI.parts.push([blob, bi, o.matrix.clone()]); bi++;
      }
    } else {
      for (let k = 0; k < 3; k++) {
        o.position.set(x, (4.4 + k * 2.1) * s, z);
        o.scale.set((3.4 - k * 0.9) * s, 3.4 * s, (3.4 - k * 0.9) * s); o.rotation.set(0, R(0, 3), 0); o.updateMatrix();
        cone.setMatrixAt(ci, o.matrix); cone.setColorAt(ci, greens[(i + k + 2) % 4]); TI.parts.push([cone, ci, o.matrix.clone()]); ci++;
      }
    }
  });
  blob.count = bi; cone.count = ci;
  for (const m of [trunk, blob, cone]) { m.castShadow = true; scene.add(m); }
}

const ZERO_M = new THREE.Matrix4().makeScale(0, 0, 0);
// ---------- props ----------
const [fireX, fireZ] = P(...D.fire);
const fireGroup = new THREE.Group(); fireGroup.position.set(fireX, 0, fireZ); scene.add(fireGroup);
{
  for (let k = 0; k < 10; k++) {
    const a = k / 10 * Math.PI * 2;
    const s = new THREE.Mesh(new THREE.DodecahedronGeometry(0.7, 0), toon('#9c9aa3'));
    s.position.set(Math.cos(a) * 2.4, 0.35, Math.sin(a) * 2.4); s.castShadow = true; fireGroup.add(s);
  }
  for (let k = 0; k < 3; k++) {
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 3.6, 7), toon('#7a4b2a'));
    l.rotation.z = Math.PI / 2; l.rotation.y = k * Math.PI / 3; l.position.y = 0.4; fireGroup.add(l);
  }
}
const flameMat1 = new THREE.MeshBasicMaterial({ color: '#ff7a1a' });
const flameMat2 = new THREE.MeshBasicMaterial({ color: '#ffd84a' });
const flames = [];
for (let k = 0; k < 4; k++) {
  const f = new THREE.Mesh(new THREE.ConeGeometry(k === 0 ? 1.4 : 0.8, k === 0 ? 3.4 : 2.2, 6), k === 0 ? flameMat1 : (k === 1 ? flameMat2 : flameMat1));
  f.position.set(k === 0 ? 0 : Math.cos(k * 2) * 0.7, 1.9, k === 0 ? 0 : Math.sin(k * 2) * 0.7); fireGroup.add(f); flames.push(f);
}
const fireLight = new THREE.PointLight('#ff9a3c', 0, 45, 1.6); fireLight.position.set(0, 4, 0); fireGroup.add(fireLight);
{
  const [wx, wz] = P(...D.well);
  const g = new THREE.Group(); g.position.set(wx, 0, wz); scene.add(g);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.4, 2.2, 12), toon('#a9a6b0')); base.position.y = 1.1; base.castShadow = true; g.add(base);
  const w = new THREE.Mesh(new THREE.CircleGeometry(1.7, 12), toon('#2f6fb0')); w.rotation.x = -Math.PI / 2; w.position.y = 2.15; g.add(w);
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.4, 3.6, 0.4), toon('#8b5a33')); p.position.set(s * 2, 3.4, 0); p.castShadow = true; g.add(p); }
  const roof = new THREE.Mesh(new THREE.ConeGeometry(3.4, 2, 4), toon('#d9533f')); roof.position.y = 6; roof.rotation.y = Math.PI / 4; roof.castShadow = true; g.add(roof);
}
{
  const [lx, lz] = P(...D.logpile);
  const g = new THREE.Group(); g.position.set(lx, 0, lz); scene.add(g);
  const pos = [[-1.2, 0.5], [0, 0.5], [1.2, 0.5], [-0.6, 1.5], [0.6, 1.5], [0, 2.5]];
  for (const p of pos) {
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 3.4, 9), toon('#a86c3c'));
    l.rotation.x = Math.PI / 2; l.position.set(p[0], p[1], 0); l.castShadow = true; g.add(l);
  }
  const stump = new THREE.Mesh(new THREE.CylinderGeometry(1, 1.1, 1.2, 10), toon('#a86c3c')); stump.position.set(0, 0.6, 3.5); g.add(stump);
}

// ---------- houses ----------
const ROOFS = ['#e0533f', '#3f7fd9', '#f0a030', '#8a5ad0', '#3fae7a', '#d9467a', '#4fb6c8', '#e07a3a'];
const logMat = toon('#b8743e'), endMat = toon('#e8c48a'), doorMat = toon('#6b3e1f');
const winMat = new THREE.MeshToonMaterial({ color: '#bfe6ff', gradientMap: grad, emissive: '#ffb84a', emissiveIntensity: 0 });
const boardMat = toon('#d8b37a');
const houses = [];
{
  const HW = 10, HD = 8, LR = 0.55, ROWS = 6;
  const logs = [], ends = [];
  for (let r = 0; r < ROWS; r++) {
    const y = LR + r * LR * 1.9;
    const off = (r % 2) * LR;
    for (const s of [-1, 1]) {
      const g = new THREE.CylinderGeometry(LR, LR, HW + 1.4, 8); g.rotateZ(Math.PI / 2); g.translate(0, y + off * 0.0, s * HD / 2); logs.push(g);
      const g2 = new THREE.CylinderGeometry(LR, LR, HD + 1.4, 8); g2.rotateX(Math.PI / 2); g2.translate(s * HW / 2, y + LR * 0.95, 0); logs.push(g2);
      for (const s2 of [-1, 1]) {
        const e = new THREE.CylinderGeometry(LR * 0.92, LR * 0.92, 0.1, 8); e.rotateZ(Math.PI / 2); e.translate(s2 * (HW / 2 + 0.72), y, s * HD / 2); ends.push(e);
      }
    }
  }
  const logGeo = mergeGeometries(logs), endGeo = mergeGeometries(ends);
  const wallH = LR + (ROWS - 1) * LR * 1.9 + LR;
  // gable triangles
  const tri = new THREE.Shape(); tri.moveTo(-HD / 2 - 0.3, 0); tri.lineTo(HD / 2 + 0.3, 0); tri.lineTo(0, 3.6); tri.lineTo(-HD / 2 - 0.3, 0);
  const gable = new THREE.ExtrudeGeometry(tri, { depth: 0.6, bevelEnabled: false });
  D.houses.forEach((hp, k) => {
    const [x, z] = P(...hp);
    const outer = new THREE.Group(); outer.position.set(x, 0, z);
    outer.rotation.y = Math.atan2(-x + 0, -z + 0) ; // face plaza (0,0)
    const g = new THREE.Group(); outer.add(g);
    const lm = new THREE.Mesh(logGeo, logMat); lm.castShadow = true; lm.receiveShadow = true; g.add(lm);
    g.add(new THREE.Mesh(endGeo, endMat));
    const inner = new THREE.Mesh(new THREE.BoxGeometry(HW - 0.4, wallH, HD - 0.4), toon('#7a4a26')); inner.position.y = wallH / 2; g.add(inner);
    const door = new THREE.Mesh(new THREE.BoxGeometry(2.4, 3.8, 0.4), doorMat); door.position.set(0, 1.9, HD / 2 + 0.45); g.add(door);
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.2, 8, 6), toon('#ffd84a')); knob.position.set(0.8, 1.9, HD / 2 + 0.7); g.add(knob);
    for (const s of [-1, 1]) {
      const w = new THREE.Mesh(new THREE.BoxGeometry(1.9, 1.6, 0.3), winMat); w.position.set(s * 3.2, 3.3, HD / 2 + 0.5); g.add(w);
      const fr = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.25, 0.4), toon('#5a3218')); fr.position.set(s * 3.2, 2.45, HD / 2 + 0.55); g.add(fr);
      const w2 = new THREE.Mesh(new THREE.BoxGeometry(0.3, 1.6, 1.9), winMat); w2.position.set(s * (HW / 2 + 0.45), 3.3, 0); g.add(w2);
    }
    // boards (barricade)
    const boards = new THREE.Group();
    for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.5, 0.25), boardMat); b.rotation.z = s * 0.7; b.position.set(0, 2.1, HD / 2 + 0.75); boards.add(b); }
    boards.visible = false; g.add(boards);
    // peeking eyes
    const eyes = new THREE.Group();
    for (const s of [-0.35, 0.35]) {
      const e = new THREE.Mesh(new THREE.SphereGeometry(0.28, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffffff' })); e.position.set(-3.2 + s, 3.35, HD / 2 + 0.7); eyes.add(e);
      const p = new THREE.Mesh(new THREE.SphereGeometry(0.13, 6, 4), new THREE.MeshBasicMaterial({ color: '#000000' })); p.position.set(-3.2 + s, 3.35, HD / 2 + 0.95); eyes.add(p);
    }
    eyes.visible = false; g.add(eyes);
    // roof
    const rm = toon(ROOFS[k % ROOFS.length]);
    const slope = Math.atan2(3.6, HD / 2 + 0.3);
    const rlen = Math.hypot(3.6, HD / 2 + 0.3) + 1.2;
    for (const s of [-1, 1]) {
      const r = new THREE.Mesh(new THREE.BoxGeometry(HW + 2.4, 0.6, rlen), rm);
      r.position.set(0, wallH + 1.8, s * (HD / 4 + 0.15));
      r.rotation.x = s * slope;
      r.castShadow = true; r.receiveShadow = true; g.add(r);
      for (let j = 1; j < 4; j++) {
        const st = new THREE.Mesh(new THREE.BoxGeometry(HW + 2.5, 0.15, 0.35), toon(new THREE.Color(ROOFS[k % ROOFS.length]).multiplyScalar(0.75)));
        st.position.set(0, 0.32, -rlen / 2 + j * rlen / 4); r.add(st);
      }
    }
    for (const s of [-1, 1]) {
      const gm = new THREE.Mesh(gable, logMat); gm.rotation.y = Math.PI / 2; gm.position.set(s * (HW / 2) - (s > 0 ? 0.6 : 0) + (s < 0 ? 0 : 0), wallH, 0);
      gm.position.x = s > 0 ? HW / 2 - 0.6 : -HW / 2; g.add(gm);
    }
    const ch = new THREE.Mesh(new THREE.BoxGeometry(1.4, 3, 1.4), toon('#a3a0aa')); ch.position.set(2.8, wallH + 3.2, -1.2); ch.castShadow = true; g.add(ch);
    const smoke = [];
    for (let j = 0; j < 3; j++) { const sm = new THREE.Mesh(new THREE.SphereGeometry(0.7, 8, 6), new THREE.MeshBasicMaterial({ color: '#f2f2f7', transparent: true, opacity: 0.6 })); g.add(sm); smoke.push(sm); }
    scene.add(outer);
    houses.push({ outer, g, boards, eyes, smoke, chimney: ch.position.clone(), base: outer.position.clone() });
  });
}

// ---------- faces ----------
function faceTex(kind) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 160;
  const x = c.getContext('2d');
  const ink = '#2a1a22';
  const ex = [92, 164], ey = 72;
  x.lineCap = 'round'; x.lineJoin = 'round';
  if (kind === 'calm' || kind === 'blink' || kind === 'happy') {
    for (const e of ex) {
      if (kind === 'calm') {
        x.fillStyle = ink; x.beginPath(); x.ellipse(e, ey, 12, 16, 0, 0, 7); x.fill();
        x.fillStyle = '#fff'; x.beginPath(); x.arc(e + 4, ey - 6, 4.5, 0, 7); x.fill();
      } else if (kind === 'blink') {
        x.strokeStyle = ink; x.lineWidth = 6; x.beginPath(); x.moveTo(e - 12, ey); x.lineTo(e + 12, ey); x.stroke();
      } else {
        x.strokeStyle = ink; x.lineWidth = 7; x.beginPath(); x.arc(e, ey + 8, 13, Math.PI * 1.15, Math.PI * 1.85); x.stroke();
      }
    }
    x.strokeStyle = ink; x.lineWidth = 6; x.beginPath(); x.arc(128, 100, 14, 0.15 * Math.PI, 0.85 * Math.PI); x.stroke();
    x.fillStyle = 'rgba(255,110,130,0.55)';
    for (const e of [58, 198]) { x.beginPath(); x.ellipse(e, 100, 15, 9, 0, 0, 7); x.fill(); }
  } else if (kind === 'scared') {
    for (const e of ex) {
      x.fillStyle = '#fff'; x.strokeStyle = ink; x.lineWidth = 5; x.beginPath(); x.arc(e, ey, 19, 0, 7); x.fill(); x.stroke();
      x.fillStyle = ink; x.beginPath(); x.arc(e, ey + 2, 6, 0, 7); x.fill();
    }
    x.strokeStyle = ink; x.lineWidth = 6;
    x.beginPath(); x.moveTo(68, 36); x.lineTo(102, 46); x.stroke();
    x.beginPath(); x.moveTo(188, 36); x.lineTo(154, 46); x.stroke();
    x.fillStyle = '#5a1e28'; x.beginPath(); x.ellipse(128, 118, 13, 17, 0, 0, 7); x.fill();
    x.fillStyle = '#8fd0ff'; x.beginPath(); x.moveTo(222, 40); x.quadraticCurveTo(238, 70, 222, 76); x.quadraticCurveTo(206, 70, 222, 40); x.fill();
  } else if (kind === 'zombie') {
    x.fillStyle = '#fffbe8'; x.strokeStyle = ink; x.lineWidth = 5;
    x.beginPath(); x.arc(90, ey, 22, 0, 7); x.fill(); x.stroke();
    x.beginPath(); x.arc(166, ey + 4, 14, 0, 7); x.fill(); x.stroke();
    x.fillStyle = '#e0241f'; x.beginPath(); x.arc(94, ey + 4, 6, 0, 7); x.fill(); x.beginPath(); x.arc(168, ey + 6, 4.5, 0, 7); x.fill();
    x.fillStyle = 'rgba(60,90,40,0.45)'; x.beginPath(); x.ellipse(90, ey + 26, 18, 6, 0, 0, 7); x.fill();
    x.fillStyle = '#4a1a24'; x.strokeStyle = ink; x.lineWidth = 4;
    x.beginPath(); x.moveTo(100, 112); x.lineTo(112, 104); x.lineTo(124, 114); x.lineTo(136, 104); x.lineTo(148, 114); x.lineTo(158, 108);
    x.lineTo(152, 132); x.lineTo(108, 132); x.closePath(); x.fill(); x.stroke();
    x.fillStyle = '#fff'; x.fillRect(116, 112, 9, 9);
  } else if (kind === 'swirl') {
    x.strokeStyle = ink; x.lineWidth = 5;
    for (const e of ex) { x.beginPath(); for (let j = 0; j < 40; j++) { const a = j * 0.45, r = j * 0.5; x.lineTo(e + Math.cos(a) * r, ey + Math.sin(a) * r); } x.stroke(); }
    x.beginPath(); x.moveTo(104, 112); for (let j = 1; j <= 6; j++) x.lineTo(104 + j * 8, 112 + (j % 2 ? -7 : 7)); x.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const FACES = {}; for (const k of ['calm', 'blink', 'happy', 'scared', 'zombie', 'swirl']) FACES[k] = faceTex(k);
const faceGeo = new THREE.SphereGeometry(1.39, 24, 16, Math.PI / 2 - 0.95, 1.9, Math.PI / 2 - 0.6, 1.2);

function spriteTex(draw, w = 128, h = 128) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); draw(x, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function bubbleDraw(sym, col) {
  return (x) => {
    x.fillStyle = '#fff'; x.strokeStyle = '#2a1a22'; x.lineWidth = 7;
    x.beginPath(); x.arc(64, 56, 44, 0, 7); x.fill(); x.stroke();
    x.beginPath(); x.moveTo(44, 92); x.lineTo(36, 122); x.lineTo(70, 98); x.fill();
    x.font = '64px Lilita'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = col; x.fillText(sym, 64, 60);
  };
}
const BUB = {
  '!': spriteTex(bubbleDraw('!', '#e8322f')),
  '?': spriteTex(bubbleDraw('?', '#3c6edc')),
  heart: spriteTex((x) => {
    x.fillStyle = '#ff5a7a'; x.strokeStyle = '#2a1a22'; x.lineWidth = 7; x.beginPath();
    x.moveTo(64, 110); x.bezierCurveTo(-10, 60, 30, 0, 64, 38); x.bezierCurveTo(98, 0, 138, 60, 64, 110); x.closePath(); x.fill(); x.stroke();
  }),
};
function wordTex(s, col) {
  return spriteTex((x, w, h) => {
    x.font = '96px Lilita'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round';
    x.strokeStyle = '#2a1a22'; x.lineWidth = 16; x.strokeText(s, w / 2, h / 2); x.fillStyle = col; x.fillText(s, w / 2, h / 2);
  }, 320, 128);
}
const PLUS1 = wordTex('+1', '#8ff05a'), SLAM = wordTex('SLAM!', '#ffd84a');

// ---------- villagers ----------
const TUNICS = ['#e74c3c', '#3498db', '#f1c40f', '#9b59b6', '#e67e22', '#1abc9c', '#ec70a0', '#34495e', '#2ecc71', '#c0392b', '#ff8fab', '#6c5ce7'];
const SKINS = ['#ffd6aa', '#f0be8c', '#cd9164', '#a06946', '#ffe1c3'];
const HAIRS = ['#3c2819', '#78461e', '#e6b43c', '#1e1e23', '#c85a28', '#f0f0eb'];
const ZGREEN = new THREE.Color('#8fd45e');
const darkMat = toon('#46322a');
const bodyGeo = new THREE.SphereGeometry(1.15, 18, 12);
const headGeo = new THREE.SphereGeometry(1.38, 22, 16);
const earGeo = new THREE.SphereGeometry(0.42, 10, 8);
const footGeo = new THREE.SphereGeometry(0.45, 10, 8);
const armGeo = new THREE.CapsuleGeometry(0.33, 0.8, 4, 8); armGeo.translate(0, -0.55, 0);
const V = [];
const N = D.frames[0].length;
for (let i = 0; i < N; i++) {
  const tunic = new THREE.Color(TUNICS[i % TUNICS.length]);
  const skin0 = new THREE.Color(SKINS[Math.floor(rnd() * SKINS.length)]);
  const hair = HAIRS[Math.floor(rnd() * HAIRS.length)];
  const skinMat = toon(skin0.clone()), tunicMat = toon(tunic.clone());
  const root = new THREE.Group(); scene.add(root);
  const body = new THREE.Group(); root.add(body);
  const torso = new THREE.Mesh(bodyGeo, tunicMat); torso.scale.set(1, 1.05, 0.95); torso.position.y = 1.55; torso.castShadow = true; body.add(torso);
  const belt = new THREE.Mesh(new THREE.TorusGeometry(1.02, 0.14, 6, 18), darkMat); belt.rotation.x = Math.PI / 2; belt.position.y = 1.25; body.add(belt);
  const feet = [];
  for (const s of [-1, 1]) { const f = new THREE.Mesh(footGeo, darkMat); f.scale.set(1, 0.7, 1.3); f.position.set(s * 0.55, 0.3, 0.1); f.castShadow = true; root.add(f); feet.push(f); }
  const arms = [];
  for (const s of [-1, 1]) {
    const pv = new THREE.Group(); pv.position.set(s * 1.1, 2.1, 0); body.add(pv);
    const a = new THREE.Mesh(armGeo, skinMat); a.castShadow = true; pv.add(a); arms.push(pv);
  }
  const head = new THREE.Group(); head.position.y = 3.65; body.add(head);
  const hm = new THREE.Mesh(headGeo, skinMat); hm.castShadow = true; head.add(hm);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(earGeo, skinMat); e.position.set(s * 1.35, 0.1, 0); head.add(e); }
  const faceMat = new THREE.MeshToonMaterial({ map: FACES.calm, transparent: true, gradientMap: grad, depthWrite: false });
  const face = new THREE.Mesh(faceGeo, faceMat); head.add(face);
  const hs = i % 5; const hmMat = toon(hair);
  if (hs === 0) { const h = new THREE.Mesh(new THREE.SphereGeometry(1.48, 20, 12, 0, Math.PI * 2, 0, 1.25), hmMat); h.rotation.x = -0.35; head.add(h); }
  else if (hs === 1) { for (let j = 0; j < 6; j++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.45, 1.2, 6), hmMat); const a = j / 6 * Math.PI * 2; c.position.set(Math.cos(a) * 0.6, 1.3, Math.sin(a) * 0.6 - 0.2); c.rotation.set(Math.sin(a) * 0.5 - 0.3, 0, -Math.cos(a) * 0.5); head.add(c); } }
  else if (hs === 2) { const h = new THREE.Mesh(new THREE.SphereGeometry(1.46, 20, 12, 0, Math.PI * 2, 0, 1.1), hmMat); h.rotation.x = -0.4; head.add(h); const b = new THREE.Mesh(new THREE.SphereGeometry(0.6, 10, 8), hmMat); b.position.set(0, 1.25, -0.7); head.add(b); }
  else if (hs === 3) { const capMat = toon(tunic.clone().multiplyScalar(0.85)); const h = new THREE.Mesh(new THREE.SphereGeometry(1.5, 20, 12, 0, Math.PI * 2, 0, 1.2), capMat); h.rotation.x = -0.3; head.add(h); const p = new THREE.Mesh(new THREE.SphereGeometry(0.35, 8, 6), toon('#ffffff')); p.position.set(0, 1.55, -0.4); head.add(p); }
  else { const c = new THREE.Mesh(new THREE.ConeGeometry(0.25, 1.1, 6), toon('#5cc04a')); c.position.set(0, 1.75, -0.2); head.add(c); const l = new THREE.Mesh(new THREE.SphereGeometry(0.4, 8, 6), toon('#5cc04a')); l.scale.set(1, 0.4, 0.7); l.position.set(0.35, 2.2, -0.2); head.add(l); }
  head.rotation.x = -0.32;
  // tools
  const act = D.acts[i];
  let tool = null;
  if (act === 'chop') {
    tool = new THREE.Group();
    const h = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 2.2, 6), toon('#8b5a33')); h.position.y = -1.6; tool.add(h);
    const b = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.7, 0.9), toon('#c9cdd6')); b.position.set(0, -2.6, 0.35); tool.add(b);
    arms[1].add(tool);
  } else if (act === 'fish') {
    tool = new THREE.Group();
    const r = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.1, 6, 5), toon('#8b5a33')); r.rotation.x = Math.PI / 2 + 0.7; r.position.set(0, -1.2, 2.4); tool.add(r);
    arms[1].add(tool);
  } else if (act === 'farm') {
    tool = new THREE.Group();
    const h = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 3, 6), toon('#8b5a33')); h.position.set(0, -1.4, 0.4); h.rotation.x = 0.5; tool.add(h);
    arms[1].add(tool);
  }
  const bub = new THREE.Sprite(new THREE.SpriteMaterial({ map: BUB['!'], depthTest: false }));
  bub.renderOrder = 10; bub.visible = false; root.add(bub);
  const aura = new THREE.Mesh(new THREE.SphereGeometry(2.6, 14, 10), new THREE.MeshBasicMaterial({ color: '#7dff4a', transparent: true, opacity: 0.0, depthWrite: false }));
  aura.position.y = 2.4; root.add(aura);
  V.push({ root, body, head, arms, feet, face, faceMat, skinMat, tunicMat, skin0, tunic0: tunic, bub, aura, tool, act, blink: rnd() * 4, seed: rnd() * 10 });
}

// ================= COOKIE EPISODE =================
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const C = h => new THREE.Color(h);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const U = V3(D.U[0], 0, D.U[1]), A = V3(D.A[0], 0, D.A[1]);   // U = rolling direction, A = camera side
const SL = (s, l, h = 0) => V3(U.x * s + A.x * l, h, U.z * s + A.z * l);
const hU = Math.atan2(U.z, U.x), hA = Math.atan2(A.z, A.x);     // villager headings
const lerpA = (a, b, k) => { const d = ((b - a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; return a + d * k; };
const TOTAL = 62.2, NF = Math.round(TOTAL * FPS);
const COLD = 3.5, CARD = 4.7;
const T_REL = 12.9, T_LAND = 13.7, T_LICK = 19.0, T_RUSH = 21.3, T_FIGHT = 24.0, T_MIKE = 27.4, T_PRAY = 30.8, T_WOB = 37.6, T_ROLL = 38.6,
  T_DIVE = 48.35, T_CRASH = 49.6, T_CRACK = 50.35, T_NOTE = 51.2, T_LOOK = 55.55, T_POUR = 57.9, T_TIM = 59.6;
const simTime = t => t < COLD ? 47.55 + t * 0.2 : t < CARD ? 0 : t;
const BOBI = 0, TIMI = 1, MIKEI = 3, STEVEI = 4, F1 = 5, F2 = 6, PRIEST = 2;
const CR = 11, CY0 = 9.6, S_END = 97, MH = 54, HL = houses[D.mikeH];
// cookie travel along U
const RK = [[38.6, 0], [39.6, 3], [41.0, 14], [43.0, 31], [43.9, 37.5], [45.6, 54], [47.1, 68], [49.6, S_END]];
const rollRaw = t => { if (t <= RK[0][0]) return 0; for (let i = 0; i < RK.length - 1; i++) if (t < RK[i + 1][0]) { const a = RK[i], b = RK[i + 1]; const k = (t - a[0]) / (b[0] - a[0]); return lerp(a[1], b[1], i === 0 ? k * k : k); } return S_END; };
const ROLL = []; for (let f = 0; f <= NF + 30; f++) { let s = 0; for (let j = -7; j <= 7; j++) s += rollRaw(Math.min((f + j) / FPS, 49.6 + (f + j) / FPS * 1e-6)); ROLL.push(f / FPS > 49.3 ? rollRaw(f / FPS) : s / 15); }
const rollAt = t => { const f = clamp(t * FPS, 0, NF); const i = Math.floor(f); return lerp(ROLL[i], ROLL[i + 1], f - i); };
let T_STEVE = 42; for (let f = 0; f < NF; f++) if (ROLL[f] > 15.3) { T_STEVE = f / FPS; break; }
const T_POP = 43.45;
const FS = [8, 34]; // fight spot

// ---------- looks ----------
V[BOBI].tunic0 = C('#ffcc1a'); V[BOBI].root.scale.setScalar(1.08);
V[TIMI].tunic0 = C('#3a8dde'); V[MIKEI].tunic0 = C('#ff6fa0'); V[STEVEI].tunic0 = C('#39b56a');
V[F1].tunic0 = C('#d8342c'); V[F2].tunic0 = C('#7a4ad0'); V[PRIEST].tunic0 = C('#ffffff');

// ---------- extra faces ----------
function face2(draw) { const c = document.createElement('canvas'); c.width = 256; c.height = 160; const x = c.getContext('2d'); x.lineCap = x.lineJoin = 'round'; x.strokeStyle = x.fillStyle = '#2a1a22'; draw(x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
FACES.sad = face2(x => { x.lineWidth = 6; for (const e of [92, 164]) { x.beginPath(); x.ellipse(e, 76, 11, 13, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(e + 3, 71, 4, 0, 7); x.fill(); x.fillStyle = '#2a1a22'; }
  x.beginPath(); x.moveTo(70, 50); x.lineTo(104, 40); x.stroke(); x.beginPath(); x.moveTo(186, 50); x.lineTo(152, 40); x.stroke(); x.beginPath(); x.arc(128, 128, 16, 1.15 * Math.PI, 1.85 * Math.PI); x.stroke(); });
FACES.star = face2(x => { for (const e of [88, 168]) { x.fillStyle = '#ffd21a'; x.lineWidth = 4; x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 11 : 27; x.lineTo(e + Math.cos(a) * r, 70 + Math.sin(a) * r); } x.closePath(); x.fill(); x.stroke(); }
  x.fillStyle = '#7a2030'; x.lineWidth = 5; x.beginPath(); x.arc(128, 104, 24, 0, Math.PI); x.closePath(); x.fill(); x.stroke(); x.fillStyle = '#ff8a9a'; x.beginPath(); x.ellipse(128, 121, 12, 7, 0, 0, 7); x.fill(); });
function eatFace(open) { return face2(x => { x.lineWidth = 7; for (const e of [92, 164]) { x.beginPath(); x.arc(e, 78, 13, Math.PI * 1.15, Math.PI * 1.85); x.stroke(); }
  if (open) { x.fillStyle = '#7a2030'; x.beginPath(); x.ellipse(128, 112, 20, 18, 0, 0, 7); x.fill(); x.stroke(); } else { x.beginPath(); x.moveTo(114, 112); x.quadraticCurveTo(128, 120, 142, 112); x.stroke(); }
  x.fillStyle = 'rgba(255,110,130,0.7)'; for (const e of [62, 194]) { x.beginPath(); x.arc(e, 108, 18, 0, 7); x.fill(); }
  x.fillStyle = '#8a5426'; for (const p of [[100, 120], [156, 126], [112, 136], [150, 104], [88, 110]]) { x.beginPath(); x.arc(p[0], p[1], 4, 0, 7); x.fill(); } }); }
FACES.scared = face2(x => { for (const e of [90, 166]) { x.fillStyle = '#fff'; x.lineWidth = 5; x.beginPath(); x.arc(e, 74, 20, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#2a1a22'; x.beginPath(); x.arc(e, 76, 6.5, 0, 7); x.fill(); }
  x.lineWidth = 6; x.beginPath(); x.moveTo(64, 46); x.lineTo(100, 32); x.stroke(); x.beginPath(); x.moveTo(192, 46); x.lineTo(156, 32); x.stroke(); x.fillStyle = '#5a1e28'; x.beginPath(); x.ellipse(128, 122, 15, 18, 0, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#8fd0ff'; x.beginPath(); x.moveTo(222, 40); x.quadraticCurveTo(238, 70, 222, 76); x.quadraticCurveTo(206, 70, 222, 40); x.fill(); });
FACES.eat0 = eatFace(false); FACES.eat1 = eatFace(true);
FACES.angry = face2(x => { x.lineWidth = 8; for (const e of [92, 164]) { x.beginPath(); x.ellipse(e, 78, 11, 13, 0, 0, 7); x.fill(); } x.beginPath(); x.moveTo(70, 46); x.lineTo(108, 62); x.stroke(); x.beginPath(); x.moveTo(186, 46); x.lineTo(148, 62); x.stroke();
  x.fillStyle = '#fff'; x.lineWidth = 5; x.beginPath(); x.roundRect(104, 102, 48, 22, 6); x.fill(); x.stroke(); for (let i = 1; i < 4; i++) { x.beginPath(); x.moveTo(104 + i * 12, 102); x.lineTo(104 + i * 12, 124); x.stroke(); } });
FACES.blank = face2(x => { for (const e of [92, 164]) { x.fillStyle = '#fff'; x.lineWidth = 5; x.beginPath(); x.arc(e, 74, 17, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#2a1a22'; x.beginPath(); x.arc(e, 74, 6, 0, 7); x.fill(); } x.lineWidth = 6; x.beginPath(); x.moveTo(114, 114); x.lineTo(142, 114); x.stroke(); });
FACES.milk = face2(x => { x.lineWidth = 7; for (const e of [92, 164]) { x.beginPath(); x.arc(e, 78, 13, Math.PI * 1.15, Math.PI * 1.85); x.stroke(); } x.fillStyle = '#fff'; x.lineWidth = 4; x.beginPath(); x.ellipse(116, 102, 17, 9, 0.15, 0, 7); x.ellipse(140, 102, 17, 9, -0.15, 0, 7); x.fill(); x.lineWidth = 6; x.beginPath(); x.arc(128, 110, 13, 0.1 * Math.PI, 0.9 * Math.PI); x.stroke(); });

// ---------- textures ----------
const starTex = spriteTex((x) => { x.fillStyle = '#ffe14a'; x.strokeStyle = '#2a1a22'; x.lineWidth = 7; x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 22 : 52; x.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); } x.closePath(); x.fill(); x.stroke(); });
const glowTex = spriteTex((x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,245,200,1)'); g.addColorStop(0.35, 'rgba(255,220,110,0.6)'); g.addColorStop(1, 'rgba(255,200,60,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });

// ---------- the cookie ----------
const cr = mulberry(99);
const edgeR = th => CR + 0.28 * Math.sin(th * 5 + 1) + 0.2 * Math.sin(th * 9 + 2);
const BITES = [];
const scallop = (th, d, r) => { for (const o of [-0.62, 0, 0.62]) BITES.push([Math.cos(th) * d - Math.sin(th) * o * r, Math.sin(th) * d + Math.cos(th) * o * r, r * 0.62]); };
function outline(bites, rot = 0) {
  const pts = [];
  for (let i = 0; i < 260; i++) { const th = i / 260 * Math.PI * 2; let r = edgeR(th); const cx = Math.cos(th), cy = Math.sin(th);
    for (const b of bites) { const p = b[0] * cx + b[1] * cy; const q = b[0] * b[0] + b[1] * b[1] - b[2] * b[2]; const disc = p * p - q; if (p > 0 && disc > 0) { const r0 = p - Math.sqrt(disc), r1 = p + Math.sqrt(disc); if (r1 > r - 0.4 && r0 < r) r = r0; } }
    const a = th + rot; pts.push([Math.cos(a) * r, Math.sin(a) * r]); }
  return pts;
}
const doughMat = toon('#dca35a'), edgeMat = toon('#c4843c'), chipMat = toon('#4a2a1a'), freckMat = toon('#c98f48'), inMat = toon('#f0c98a');
const CHIPS = []; for (let i = 0; i < 400 && CHIPS.length < 44; i++) { const a = cr() * 6.283, r = Math.sqrt(cr()) * 9.6, f = CHIPS.length % 2 ? 1 : -1; const x = Math.cos(a) * r, y = Math.sin(a) * r; if (CHIPS.some(c => c.f === f && Math.hypot(c.x - x, c.y - y) < 2.5)) continue; CHIPS.push({ x, y, f, s: 0.75 + cr() * 0.55, r: cr() * 3 }); }
const FRECK = []; for (let i = 0; i < 60; i++) { const a = cr() * 6.283, r = Math.sqrt(cr()) * 10; FRECK.push({ x: Math.cos(a) * r, y: Math.sin(a) * r, f: i % 2 ? 1 : -1, s: 0.35 + cr() * 0.5 }); }
const inPoly = (pts, x, y) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [xi, yi] = pts[i], [xj, yj] = pts[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };
const HTH = 1.5; // half thickness (+bevel)
function cookieMesh(pts, rot = 0) {
  const g = new THREE.Group(); const sh = new THREE.Shape(pts.map(p => new THREE.Vector2(...p)));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: HTH * 2 - 1.2, bevelEnabled: true, bevelThickness: 0.6, bevelSize: 0.5, bevelOffset: -0.5, bevelSegments: 3, curveSegments: 1 }); geo.translate(0, 0, -HTH + 0.6);
  const m = new THREE.Mesh(geo, [doughMat, edgeMat]); m.castShadow = m.receiveShadow = true; g.add(m);
  const cg = new THREE.DodecahedronGeometry(1, 0), fg = new THREE.SphereGeometry(1, 8, 6); const cs = Math.cos(rot), sn = Math.sin(rot);
  for (const c of CHIPS) { const x = c.x * cs - c.y * sn, y = c.x * sn + c.y * cs; if (!inPoly(pts, x * 1.06, y * 1.06) || !inPoly(pts, x * 0.97, y * 0.97)) continue; const k = new THREE.Mesh(cg, chipMat); k.position.set(x, y, c.f * HTH * 0.98); k.scale.set(c.s, c.s, 0.5); k.rotation.z = c.r; k.castShadow = true; g.add(k); }
  for (const c of FRECK) { const x = c.x * cs - c.y * sn, y = c.x * sn + c.y * cs; if (!inPoly(pts, x * 1.05, y * 1.05)) continue; const k = new THREE.Mesh(fg, freckMat); k.position.set(x, y, c.f * HTH); k.scale.set(c.s, c.s, 0.07); g.add(k); }
  return g;
}
const BS = [[]]; // bite stages
scallop(0.55, 11.2, 2.6); scallop(2.5, 11.3, 2.4); scallop(5.6, 11.2, 2.2); BS.push(BITES.slice());
scallop(1.5, 11.6, 2.6); scallop(3.25, 11.3, 2.6); BS.push(BITES.slice());
scallop(3.9, 11.4, 2.4); BS.push(BITES.slice()); scallop(3.98, 10.2, 3.0); BS.push(BITES.slice());
const cookie = new THREE.Group(); cookie.rotation.order = 'YXZ'; scene.add(cookie);
const spin = new THREE.Group(); cookie.add(spin);
const stages = BS.map(b => { const m = cookieMesh(outline(b)); spin.add(m); return m; });
const YAW = Math.atan2(A.x, A.z); // local z -> A, local x -> -U
cookie.rotation.y = YAW;
// halves
const ROT_END = S_END / CR;
const halves = [-1, 1].map(sg => {
  const full = outline(BS[4], ROT_END % (Math.PI * 2)); const zig = y => Math.sin(y * 1.9) * 0.9 + ((Math.floor(y / 1.7) & 1) ? 0.55 : -0.55);
  const ys = full.filter(p => sg * p[0] > 1.6); const a0 = p => { let a = Math.atan2(p[1], p[0] * sg); return a; };
  ys.sort((p, q) => a0(p) - a0(q)); const yb = ys[0][1], yt = ys[ys.length - 1][1]; const z = []; for (let i = 0; i <= 22; i++) { const y = lerp(yt + 0.3, yb - 0.3, i / 22); z.push([zig(y), y]); }
  const g = cookieMesh(ys.concat(z), ROT_END % (Math.PI * 2)); const piv = new THREE.Group(); g.position.set(-sg * 2.5, 10, 0); piv.add(g); scene.add(piv); return { piv, sg };
});
// halo + glow for the religion
const halo = new THREE.Mesh(new THREE.TorusGeometry(5, 0.45, 8, 40), new THREE.MeshBasicMaterial({ color: '#ffe45a' })); halo.rotation.x = Math.PI / 2; scene.add(halo);
const halog = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); halog.scale.setScalar(46); scene.add(halog);

// ---------- giant hand ----------
const hand = new THREE.Group(); hand.rotation.order = 'YXZ'; scene.add(hand);
const fingers = [];
{
  const sk = toon('#ffc79a'), nail = toon('#ffe6d6'), slv = toon('#f4f4ff'), slv2 = toon('#6c5ce7');
  const add = (geo, m, p, s, par = hand) => { const q = new THREE.Mesh(geo, m); q.position.set(...p); if (s) q.scale.set(...s); q.castShadow = true; par.add(q); return q; };
  const sp = new THREE.SphereGeometry(1, 22, 16);
  add(sp, sk, [0, 15, 0], [8, 6.5, 6]);
  add(new THREE.CylinderGeometry(4.2, 5, 14, 20), sk, [0, 24, 0]);
  add(new THREE.CylinderGeometry(6.6, 6.2, 5, 24), slv, [0, 30, 0]);
  add(new THREE.CylinderGeometry(7.6, 6.4, 120, 24), slv2, [0, 92, 0]);
  for (let i = 0; i < 5; i++) { const th = i === 4; const pv = new THREE.Group(); pv.position.set(th ? 1.5 : -5.4 + i * 3.6, 14, th ? 4.5 : -4); hand.add(pv);
    const L = th ? 9 : [10, 11.5, 11.2, 9.6][i]; const R0 = th ? 2.1 : 1.75;
    add(new THREE.CapsuleGeometry(R0, L * 0.5, 6, 14), sk, [0, -L * 0.3, 0], null, pv); const p2 = new THREE.Group(); p2.position.y = -L * 0.62; pv.add(p2);
    add(new THREE.CapsuleGeometry(R0 * 0.95, L * 0.42, 6, 14), sk, [0, -L * 0.25, 0], null, p2);
    add(sp, nail, [0, -L * 0.46, (th ? 1 : -1) * R0 * 0.75], [R0 * 0.62, R0 * 0.8, R0 * 0.3], p2);
    fingers.push({ pv, p2, sg: th ? 1 : -1 }); }
}
function setHand(pos, open, rz = 0) { hand.visible = true; hand.position.copy(pos); hand.rotation.set(0, YAW, rz); fingers.forEach(f => { f.pv.rotation.x = -f.sg * (0.22 + open); f.p2.rotation.x = f.sg * (0.62 + open * 0.35); }); }
// clouds
const cloudG = new THREE.Group(); scene.add(cloudG);
{ const cm = toon('#ffffff', { emissive: '#b8c4d4' }); const g = new THREE.SphereGeometry(1, 14, 10); for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 6 + (i % 5) * 7; const m = new THREE.Mesh(g, cm); m.position.set(Math.cos(a) * r * 1.3, Math.sin(i * 3.1) * 4, Math.sin(a) * r); const s = 10 + (i % 4) * 3 - r * 0.12; m.scale.set(s * 1.2, s * 0.8, s); cloudG.add(m); } }
// milk glass + stream
const glass = new THREE.Group(); hand.add(glass);
{ const g = new THREE.Mesh(new THREE.CylinderGeometry(5.6, 4.6, 14, 26, 1, true), new THREE.MeshToonMaterial({ color: '#dff2ff', gradientMap: grad, transparent: true, opacity: 0.45, side: THREE.DoubleSide })); glass.add(g);
  const r = new THREE.Mesh(new THREE.TorusGeometry(5.6, 0.25, 8, 30), toon('#ffffff')); r.rotation.x = Math.PI / 2; r.position.y = 7; glass.add(r);
  const m = new THREE.Mesh(new THREE.CylinderGeometry(5.1, 4.3, 10.5, 26), toon('#ffffff', { emissive: '#8a8a98' })); m.position.y = -1.6; glass.add(m); glass.userData.milk = m; glass.position.set(0, -3, 0); glass.rotation.x = Math.PI; }
const milkMat = toon('#ffffff', { emissive: '#8a8a98' });
const stream = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 2.1, 1, 16), milkMat); scene.add(stream);
const puddle = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.16, 36), milkMat); scene.add(puddle);

// ---------- fortune note ----------
function noteTex(bitten) { const c = document.createElement('canvas'); c.width = 1280; c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#fffdf2'; x.fillRect(0, 0, 1280, 512); x.strokeStyle = '#e0533f'; x.lineWidth = 12; x.strokeRect(22, 22, 1236, 468);
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#2a1a22'; x.font = '128px Lilita'; x.fillText('YOU ARE BEING', 640, 155); x.fillStyle = '#e0322f'; x.font = '215px Lilita'; x.fillText('WATCHED', 640, 345);
  if (bitten) { x.globalCompositeOperation = 'destination-out'; for (const b of [[0, 512, 200], [170, 420, 115], [20, 270, 120], [270, 512, 100], [130, 300, 80], [300, 420, 70]]) { x.beginPath(); x.arc(...b, 0, 7); x.fill(); } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const noteG = new THREE.Group(); scene.add(noteG);
const noteGeo = new THREE.PlaneGeometry(24, 9.6, 30, 4);
const noteMs = [0, 1].map(b => { const m = new THREE.Mesh(noteGeo, new THREE.MeshBasicMaterial({ map: noteTex(b), side: THREE.DoubleSide, alphaTest: 0.5 })); m.castShadow = true; noteG.add(m); return m; });
noteG.rotation.y = YAW;

// ---------- small props ----------
const pot = new THREE.Group(); scene.add(pot);
{ const m = toon('#3d3d4a'); const b = new THREE.Mesh(new THREE.SphereGeometry(2.6, 20, 14, 0, 7, 0.9, 2.3), m); b.position.y = 3.6; b.castShadow = true; pot.add(b); const r = new THREE.Mesh(new THREE.TorusGeometry(2.1, 0.3, 8, 24), m); r.rotation.x = Math.PI / 2; r.position.y = 5.2; pot.add(r);
  const s = new THREE.Mesh(new THREE.CircleGeometry(2, 20), toon('#8fae3a')); s.rotation.x = -Math.PI / 2; s.position.y = 5.1; pot.add(s); }
function turnip(sc) { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), toon('#f6e6f2')); b.scale.set(1, 0.9, 1); g.add(b); const t = new THREE.Mesh(new THREE.SphereGeometry(1.02, 14, 8, 0, 7, 0, 1.2), toon('#b455b0')); t.scale.set(1, 0.9, 1); g.add(t); for (let i = 0; i < 3; i++) { const l = new THREE.Mesh(new THREE.ConeGeometry(0.22, 1.3, 5), toon('#5cc04a')); l.position.set(Math.sin(i * 2.1) * 0.3, 1.35, Math.cos(i * 2.1) * 0.3); l.rotation.set(Math.cos(i * 2.1) * 0.4, 0, -Math.sin(i * 2.1) * 0.4); g.add(l); } g.scale.setScalar(sc); g.traverse(o => o.castShadow = true); return g; }
const potTurnip = turnip(0.8); potTurnip.position.set(0.5, 5.3, 0.4); pot.add(potTurnip);
const headTurnip = turnip(0.85); scene.add(headTurnip);
const bowls = [];
for (let i = 0; i < 16; i++) { if (i > 1 && i < 8) { bowls.push(null); continue; } const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.95, 14, 8, 0, 7, Math.PI / 2, Math.PI / 2), toon('#a8703c', { side: THREE.DoubleSide })); g.add(b); const s = new THREE.Mesh(new THREE.CircleGeometry(0.85, 14), toon('#8fae3a')); s.rotation.x = -Math.PI / 2; s.position.y = -0.08; g.add(s); g.position.set(0, 2.1, 1.9); V[i].body.add(g); bowls.push(g); }
const glob = new THREE.Mesh(new THREE.SphereGeometry(0.5, 10, 8), toon('#8fae3a')); scene.add(glob);
const splat = []; for (let i = 0; i < 22; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 6), toon('#8fae3a')); scene.add(m); splat.push(m); }
// cookie hats for the religion
const hats = V.map((v, i) => { const g = new THREE.Group(); if (i === PRIEST) { const m = new THREE.Mesh(new THREE.ConeGeometry(1.5, 3.4, 5), toon('#ffd84a')); m.position.y = 2.6; g.add(m); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 0.3, 14), doughMat); c.rotation.x = Math.PI / 2; c.position.set(0, 2.2, 1.0); g.add(c); for (let j = 0; j < 4; j++) { const k = new THREE.Mesh(new THREE.SphereGeometry(0.17, 6, 5), chipMat); k.position.set(Math.cos(j * 1.6) * 0.45, 2.2 + Math.sin(j * 1.6) * 0.45, 1.18); g.add(k); } }
  else { const c = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 0.45, 16), doughMat); c.position.y = 1.55; g.add(c); for (let j = 0; j < 5; j++) { const k = new THREE.Mesh(new THREE.SphereGeometry(0.22, 6, 5), chipMat); k.position.set(Math.cos(j * 1.256) * 0.85, 1.8, Math.sin(j * 1.256) * 0.85); g.add(k); } }
  g.visible = false; v.head.add(g); return g; });
const crate = new THREE.Mesh(new THREE.BoxGeometry(4.4, 2.4, 3.4), toon('#b8743e')); crate.castShadow = true; scene.add(crate);
const torches = []; for (const s of [-13.5, 13.5]) { const g = new THREE.Group(); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.35, 7, 7), toon('#8b5a33')); p.position.y = 3.5; p.castShadow = true; g.add(p); const f = new THREE.Mesh(new THREE.ConeGeometry(0.9, 2.6, 7), flameMat1); f.position.y = 8.1; g.add(f); const f2 = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.6, 7), flameMat2); f2.position.set(0, 7.8, 0.3); g.add(f2); g.position.copy(SL(s, 6)); g.userData.f = f; scene.add(g); torches.push(g); }
// crumbs & chips the gags use
const bigCrumb = new THREE.Mesh(new THREE.DodecahedronGeometry(1.35, 0), doughMat); bigCrumb.castShadow = true; scene.add(bigCrumb);
{ const k = new THREE.Mesh(new THREE.DodecahedronGeometry(0.5, 0), chipMat); k.position.set(0.5, 1.0, 0.4); bigCrumb.add(k); const k2 = k.clone(); k2.position.set(-0.8, 0.3, 0.8); bigCrumb.add(k2); }
const mikeChip = new THREE.Group(); scene.add(mikeChip);
{ const g = new THREE.Mesh(new THREE.SphereGeometry(2.7, 8, 6), chipMat); g.scale.set(1.25, 1, 1); g.castShadow = true; mikeChip.add(g); const h = new THREE.Mesh(new THREE.SphereGeometry(0.5, 8, 6), toon('#8a5a40')); h.position.set(-0.9, 1.6, 1.4); h.scale.set(1.6, 0.7, 0.6); mikeChip.add(h); }
const steveCrumb = new THREE.Mesh(new THREE.DodecahedronGeometry(0.7, 0), doughMat); V[STEVEI].body.add(steveCrumb); steveCrumb.position.set(0, 2.6, 1.7);
const tongue = new THREE.Mesh(new THREE.CapsuleGeometry(0.32, 0.9, 4, 10), toon('#ff7a94')); V[TIMI].head.add(tongue);
const timPaper = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.5), new THREE.MeshBasicMaterial({ color: '#fffdf2', side: THREE.DoubleSide })); V[TIMI].head.add(timPaper); timPaper.position.set(0.5, -0.75, 1.9); timPaper.rotation.set(-0.5, 0.2, 0.3);
const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.6, 1.4, 14), toon('#e0533f')); V[BOBI].arms[1].add(cup); cup.position.set(0, -1.9, 0.1);
const cupMilk = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 0.1, 14), milkMat); cupMilk.position.y = -0.7; cup.add(cupMilk);
const rock = new THREE.Group(); rock.position.copy(SL(S_END + 15.5, 0)); scene.add(rock);
for (const [x, y, z, s] of [[0, 4, 0, 7], [3, 2, 5, 4], [2, 2, -6, 4.5], [5, 6, 0, 5]]) { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), toon('#a7a39c')); m.position.copy(SL(x, z, y)); m.rotation.set(x, y, z); m.castShadow = m.receiveShadow = true; rock.add(m); }
const blob = new THREE.Mesh(new THREE.CircleGeometry(1, 40), new THREE.MeshBasicMaterial({ color: '#1a2a10', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 })); blob.rotation.x = -Math.PI / 2; blob.position.y = 0.12; scene.add(blob);
const track = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), toon('#b98a52', { polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5 })); track.rotation.order = 'YXZ'; track.rotation.set(-Math.PI / 2, YAW, 0); track.receiveShadow = true; scene.add(track);

// ---------- particle pools ----------
const CRN = 520; const crumbI = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), toon('#ffffff'), CRN); crumbI.frustumCulled = false; crumbI.castShadow = true; scene.add(crumbI);
const CCOL = [C('#dca35a'), C('#c4843c'), C('#4a2a1a'), C('#f0c98a')]; const WCOL = [C('#b8743e'), C('#8a5426'), C('#e8c48a'), C('#d9467a')]; const MCOL = [C('#ffffff')], GCOL = [C('#8fae3a'), C('#a9c850')];
for (let i = 0; i < CRN; i++) crumbI.setColorAt(i, CCOL[0]);
const puffs = []; for (let i = 0; i < 90; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshToonMaterial({ color: '#e8d4b0', gradientMap: grad, transparent: true, depthWrite: false })); scene.add(m); puffs.push(m); }
const waves = []; for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.03, 6, 64), new THREE.MeshBasicMaterial({ color: '#fff2d0', transparent: true, depthWrite: false })); r.rotation.x = Math.PI / 2; scene.add(r); waves.push(r); }
const stars = []; for (let i = 0; i < 80; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex, depthTest: false })); s.renderOrder = 12; scene.add(s); stars.push(s); }
const hearts = []; for (let i = 0; i < 10; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: BUB.heart, depthTest: false, transparent: true })); s.renderOrder = 12; scene.add(s); hearts.push(s); }
// bursts: [t, pos, count, speed, up, size, colors, life]
const BURSTS = [
  [T_LAND, V3(0, 1, 0), 70, 17, 18, 0.5, GCOL, 1.5], [T_LAND, V3(0, 1, 0), 40, 14, 16, 0.5, CCOL, 1.5],
  [49.55, SL(S_END + 9, 0, 8), 110, 15, 16, 0.75, CCOL, 1.7], [T_CRACK, SL(S_END, 0, 10), 60, 13, 13, 0.6, CCOL, 1.7],
  [T_STEVE, SL(21, 0, 1), 14, 8, 10, 0.35, CCOL, 1], [44.85, SL(MH - 3, 0, 4), 90, 16, 17, 0.75, WCOL, 1.6], [45.4, SL(MH + 2, 0, 4), 70, 15, 15, 0.7, WCOL, 1.6],
];
for (let i = 0; i < 16; i++) BURSTS.push([21.9 + i * 0.16, SL(-9 + (i * 5.3) % 18, 3 + (i % 2), 4 + i % 3), 9, 6, 9, 0.32, CCOL, 0.9]);
for (let i = 0; i < 9; i++) BURSTS.push([34.4 + i * 0.36, SL(9.2, 0.8, 3.4), 9, 5, 7, 0.3, CCOL, 0.8]);
for (let i = 0; i < 12; i++) BURSTS.push([T_POUR + 0.12 + i * 0.1, SL(97, 22, 5.5), 14, 8, 8, 0.42, MCOL, 0.8]);
const hrg = mulberry(5); const HR = Array.from({ length: 2000 }, () => hrg());
const PUFFS = [[T_LAND, V3(0, 0, 0), 18, 13, 2.4], [T_CRASH, SL(S_END + 9, 0), 14, 10, 2.2], [T_CRACK + 0.35, SL(S_END, 0), 14, 12, 1.8], [44.9, SL(MH, 3), 14, 11, 2.2], [T_STEVE, SL(21, 0), 6, 6, 1.2], [T_DIVE + 0.35, SL(85, 9), 8, 6, 1.2]];

// ---------- crowd simulation (deterministic, done once at load) ----------
const sr = mulberry(7); const SRR = (a, b) => a + (b - a) * sr();
const F_ = 8; const SIM = new Float32Array(NF * N * F_); // s,l,y,head,walk,spd,st,roll
const HB = houses.map((h, k) => { const p = h.base; return [p.x * U.x + p.z * U.z, p.x * A.x + p.z * A.z, k]; });
const TB = D.trees.map(t => { const [x, z] = P(...t); return [x * U.x + z * U.z, x * A.x + z * A.z]; });
const pondS = pondX * U.x + pondZ * U.z, pondL = pondX * A.x + pondZ * A.z;
function pushOut(q, t) {
  for (const h of HB) { if (h[2] === D.mikeH && t > 44.5) continue; const ds = q.s - h[0], dl = q.l - h[1], d = Math.hypot(ds, dl); if (d < 7.6 && d > 1e-6) { q.s = h[0] + ds / d * 7.6; q.l = h[1] + dl / d * 7.6; } }
  for (const h of TB) { const ds = q.s - h[0], dl = q.l - h[1]; if (Math.abs(ds) < 2.6 && Math.abs(dl) < 2.6) { const d = Math.hypot(ds, dl); if (d < 2.6 && d > 1e-6) { q.s = h[0] + ds / d * 2.6; q.l = h[1] + dl / d * 2.6; } } }
  const dp = Math.hypot(q.s - pondS, q.l - pondL); if (dp < 28) { q.s = pondS + (q.s - pondS) / dp * 28; q.l = pondL + (q.l - pondL) / dp * 28; }
}
{
  // headings here are in (s,l) space; converted to world on write: world dir = U*cos + A*sin
  const toWorld = h => { const c = Math.cos(h), s = Math.sin(h); return Math.atan2(U.z * c + A.z * s, U.x * c + A.x * s); };
  const Q = [];
  const free = (s, l) => HB.every(h => Math.hypot(s - h[0], l - h[1]) > 9) && TB.every(h => Math.hypot(s - h[0], l - h[1]) > 4) && Math.hypot(s - pondS, l - pondL) > 30;
  const [fx0, fz0] = P(D.field[0], D.field[1]), [fx1, fz1] = P(D.field[2], D.field[3]);
  for (let i = 0; i < N; i++) {
    let s, l; const act = D.acts[i];
    if (act === 'sit') { const a = Math.PI * (1.12 + (i - 8) / 7 * 0.76); s = Math.cos(a) * 8.5; l = Math.sin(a) * 8.5; }
    else if (act === 'farm') { const x = SRR(fx0 + 3, fx1 - 3), z = SRR(fz0 + 3, fz1 - 3); s = x * U.x + z * U.z; l = x * A.x + z * A.z; }
    else { let g = 0; do { const r = (i % 3) ? SRR(18, 60) : SRR(40, 125), a = SRR(0, 6.283); s = Math.cos(a) * r; l = Math.sin(a) * r; g++; } while ((!free(s, l) || (Math.abs(s) < 14 && l > 0 && l < 48)) && g < 300); }
    Q.push({ i, s, l, y: 0, h: act === 'sit' ? Math.atan2(-l, -s) : SRR(0, 6.28), w: SRR(0, 9), sp: 0, st: 0, roll: 0, ts: s, tl: l, pause: SRR(0, 2), react: sr(), mul: SRR(0.85, 1.15), ft: -9, fv: [0, 0], g: -1 });
  }
  const order = Q.filter(q => q.i > 6).sort((a, b) => Math.hypot(a.s, a.l) - Math.hypot(b.s, b.l)); order.forEach((q, k) => q.g = k);
  const rushSlot = k => { if (k < 7) return [-6 + k * 2, 0, 1]; k -= 7; const side = k % 2 ? 1 : -1; k >>= 1; const row = Math.floor(k / 11), c = k % 11; return row < 3 ? [-12 + c * 2.4 + (row % 2) * 1.2, side * (4 + row * 2.5), 0] : null; };
  const praySlot = k => { let row = 0, n = 5; while (k >= n) { k -= n; row++; n = Math.min(9, n + 1); } return row < 7 ? [(k - (n - 1) / 2) * 3.4 + (row % 2) * 0.6, 12.5 + row * 3.5] : null; };
  const noteSlot = k => { const row = Math.floor(k / 10); if (row > 6) return null; const c = k % 10; return [S_END + (c - 4.5) * 4.1 + (row % 2) * 2, 12 + row * 4.2]; };
  let snapped = {};
  const snap = (name, t, t0, fn) => { if (!snapped[name] && t >= t0) { snapped[name] = 1; Q.forEach(fn); } };
  for (let f = 0; f < NF; f++) {
    const t = f / FPS, dt = 1 / FPS;
    snap('ring', t, 17.3, q => { if (q.g >= 0 && q.g < 80) { const r = Math.floor(q.g / 22), c = q.g % 22; const a = Math.PI / 2 + 0.55 + (c + (r % 2) * 0.5) / 22 * (2 * Math.PI - 1.1); const rr_ = 17 + r * 3.4; q.s = Math.cos(a) * rr_; q.l = Math.sin(a) * rr_; q.st = 6; q.h = a + Math.PI; q.roll = q.y = 0; } else if (q.st === 1) q.st = 0; });
    snap('fight', t, T_FIGHT, q => { if (q.g >= 0 && Math.hypot(q.s - FS[0], q.l - FS[1]) < 13) { q.s += 30; } });
    snap('mike', t, T_MIKE, q => { if (q.g >= 0 && Math.abs(q.l) < 14 && q.s > 26 && q.s < 62) { q.l = -30 - q.react * 20; q.s = 10; } });
    snap('pray', t, T_PRAY, q => { if (q.g < 0) return; const p = praySlot(q.g); q.y = 0; if (p) { [q.s, q.l] = p; q.h = -Math.PI / 2; q.st = 9; } else { if (Math.hypot(q.s, q.l) < 36) { const a = Math.PI + q.react * Math.PI; q.s = Math.cos(a) * 42; q.l = Math.sin(a) * 42; } q.st = 0; q.ts = q.s; q.tl = q.l; } });
    snap('note', t, 52.6, q => { if (q.g < 0) return; const p = noteSlot(q.g); if (p) { [q.s, q.l] = p; q.s += SRR(-0.6, 0.6); q.l += SRR(-0.6, 0.6); q.h = Math.atan2(-q.l, S_END - q.s); q.st = 6; q.y = q.roll = 0; } });
    snap('milk', t, 57.0, q => { if (q.g >= 0 && Math.abs(q.s - S_END) < 9.5 && q.l < 70) { const sg = q.s < S_END ? -1 : 1; q.s = S_END + sg * (10 + q.react * 9); q.h = Math.atan2(22 - q.l, S_END - q.s); } });
    const cs = rollAt(t);
    for (const q of Q) {
      if (q.g < 0) continue;
      let ds = 0, dl = 0, sp = 0; const R0 = Math.hypot(q.s, q.l);
      if (q.st === 0 && t > 10.2 + q.react * 0.8 && t < 14) q.st = 1;
      if (f === Math.round(T_LAND * FPS) && R0 < 15) { q.st = 3; q.ft = t; q.fv = [q.s / R0 * 15, q.l / R0 * 15]; }
      if (q.st === 3) { const p = (t - q.ft) / 0.9; if (p >= 1) { q.st = 4; q.ft = t; q.y = q.roll = 0; } else { q.s += q.fv[0] * dt; q.l += q.fv[1] * dt; q.y = 8 * Math.sin(Math.PI * p); q.roll = p * 9.4; } }
      else if (q.st === 4) { if (t - q.ft > 1.3) q.st = 6; }
      if (t >= T_RUSH + q.react * 0.25 && t < T_PRAY && (q.st === 6)) { q.st = 5; const p = rushSlot(q.g); if (p) { q.ts = p[0]; q.tl = p[1]; q.top = p[2]; } else { q.ts = q.s * 0.8; q.tl = q.l * 0.8; } }
      if (q.st === 5) { ds = q.ts - q.s; dl = q.tl - q.l; const d = Math.hypot(ds, dl); if (d < 0.8) { q.st = 8; q.s = q.ts; q.l = q.tl; ds = dl = 0; q.h = q.top ? Math.PI / 2 : Math.atan2(-Math.sign(q.l || 1), 0); if (q.top) q.y = CY0 + Math.sqrt(116 - q.s * q.s) - 0.1; } else sp = 24 * q.mul; }
      if (q.st === 9 && t > 38.0 + q.react * 0.4) { q.st = 10; q.ft = t; }
      if (q.st === 10) { q.h = lerpA(q.h, Math.atan2(-q.l, cs - q.s), 0.3); if (t > 38.9 + q.react * 0.5) q.st = 2; }
      if (t > 39 && t < T_CRASH + 1 && q.st === 0) { const d = Math.hypot(q.s - cs, q.l); if (d < 40 && Math.abs(q.l) < 26) q.st = 2; }
      if (q.st === 2) {
        const sd = q.l >= 0 ? 1 : -1; const al = q.s - cs; ds = 0.55 + q.react * 0.4; dl = sd * (Math.abs(q.l) < 14 ? 1.5 : 0.35) ; if (al < -8) { ds = 0.2; dl = sd * 0.1; }
        sp = 15 * q.mul; if (al < -22 || Math.abs(q.l) > 42) { q.st = 0; q.ts = q.s; q.tl = q.l; }
      }
      if (q.st === 0) { if (q.pause > 0) q.pause -= dt; else if (Math.hypot(q.ts - q.s, q.tl - q.l) < 0.9) { q.pause = SRR(0.6, 2.5); if (D.acts[q.i] === 'walk') for (let j = 0; j < 12; j++) { const a = q.s + SRR(-24, 24), b = q.l + SRR(-24, 24); if (Math.hypot(a, b) < 128 && Math.hypot(a, b) > 14 && free(a, b) && !(Math.abs(b) < 14 && a > 0) && !(a > 78 && b > 0 && b < 48)) { q.ts = a; q.tl = b; break; } } } else { ds = q.ts - q.s; dl = q.tl - q.l; sp = 3.6 * q.mul; } }
      if (q.st === 6 && t > T_LOOK + q.react * 0.3) q.st = 11;
      const d = Math.hypot(ds, dl);
      if (d > 1e-6 && sp > 0) { q.s += ds / d * sp * dt; q.l += dl / d * sp * dt; q.w += sp * dt * 1.8 * (sp > 10 ? 0.75 : 1); q.h = lerpA(q.h, Math.atan2(dl, ds), Math.min(1, dt * 12)); q.sp = sp; } else q.sp = 0;
      if (q.st === 0 || q.st === 2 || q.st === 5) pushOut(q, t);
    }
    // light separation
    for (let a = 0; a < N; a++) { const qa = Q[a]; if (qa.g < 0 || (qa.st !== 2 && qa.st !== 5)) continue; for (let b = 0; b < N; b++) { const qb = Q[b]; if (a === b || qb.g < 0 || qb.y > 0.1) continue; const ds = qa.s - qb.s, dl = qa.l - qb.l; if (Math.abs(ds) < 1.9 && Math.abs(dl) < 1.9) { const d = Math.hypot(ds, dl); if (d < 1.9 && d > 1e-6) { qa.s += ds / d * (1.9 - d) * 0.4; qa.l += dl / d * (1.9 - d) * 0.4; } } } }
    for (const q of Q) { const o = (f * N + q.i) * F_; SIM[o] = q.s; SIM[o + 1] = q.l; SIM[o + 2] = q.y; SIM[o + 3] = toWorld(q.h); SIM[o + 4] = q.w; SIM[o + 5] = q.sp; SIM[o + 6] = q.st; SIM[o + 7] = q.roll; }
  }
}
const FW = h => { const c = Math.cos(h), s = Math.sin(h); return Math.atan2(U.z * c + A.z * s, U.x * c + A.x * s); };
const HA = FW(Math.PI / 2), HMA = FW(-Math.PI / 2), HU = FW(0), HMU = FW(Math.PI);

// ---------- heroes: explicit functions of time -> {s,l,y,h,w,sp,roll,fk,arms,bub,...} ----------
const sgn = Math.sign;
function runPos(i, t) { // chase
  const gap = (i === BOBI ? 9.5 : 5.2) - ss(43, 47, t) * 1.6; const s = rollAt(t) + CR + gap; const start = i === BOBI ? 16 : 12.5;
  const ss_ = Math.max(start, s); const dodge = ss(38, 46, ss_) * (1 - ss(62, 72, ss_));
  return [ss_, (i === BOBI ? 2.2 : -1.8) * (1 - dodge) - 11 * dodge];
}
function hero(i, t) {
  const B = i === BOBI; const o = { s: 0, l: 0, y: 0, h: HA, w: 0, sp: 0, roll: 0, fk: 'calm', pose: null, bub: null, fat: 0, vis: true, sit: false };
  const move = (fn, t) => { const a = fn(t - 0.04), b = fn(t + 0.04); const ds = b[0] - a[0], dl = b[1] - a[1]; o.sp = Math.hypot(ds, dl) / 0.08; [o.s, o.l] = fn(t); if (o.sp > 1) { o.h = FW(Math.atan2(dl, ds)); o.w = t * (o.sp > 8 ? 17 : 10); } };
  if (t < T_LAND) { o.s = B ? -3 : 3; o.l = 9; o.sit = t < 10.6; o.h = FW(Math.PI / 2 + (B ? -0.12 : 0.12));
    if (t < 10.2) { o.pose = 'bowl'; o.fk = B ? (t > 7.6 ? 'sad' : 'blink') : (t > 7.4 ? 'happy' : 'calm'); if (B && t < 7.6) o.fk = 'calm'; }
    else { o.pose = t > 12.4 ? 'up' : 'look'; o.look = 1; o.h = FW(-Math.PI / 2); o.fk = t > 11.6 ? 'scared' : 'calm'; o.bub = t > 10.4 && t < 11.6 ? '?' : t > 12.6 ? '!' : null; o.bt = t < 12 ? t - 10.4 : t - 12.6; } return o; }
  if (t < 17.3) { const p = clamp((t - T_LAND) / 0.85, 0, 1); o.s = B ? -3 : 3; o.l = lerp(9, 18, p); o.y = 6 * Math.sin(Math.PI * p); o.roll = p < 1 ? p * 6.28 : 0; o.fk = 'swirl'; o.sit = p >= 1; o.stars = p >= 1 && t < 15.8;
    if (t > 15.8) { o.fk = B ? 'blank' : 'happy'; if (B && t > 16.25 && t < 16.5) o.fk = 'blink'; if (!B) o.pose = 'cheer'; } return o; }
  if (t < T_RUSH) { if (B) { o.s = -4.5; o.l = 18; o.h = HMA; o.fk = 'blank'; o.bub = t > 19.0 && t < 20.2 ? '!' : null; o.bt = t - 19; return o; }
    move(x => [1 + 0 * x, lerp(17, 4.6, ss(17.5, 18.7, x))], t); if (o.sp <= 1) o.h = HMA; o.fk = 'calm'; if (t > 18.75 && t < 20.2) { o.tongue = 0.5 + 0.5 * Math.sin((t - 18.75) * 13 - 1.5); o.fk = 'happy'; } if (t >= 20.2) { o.h = FW(Math.PI / 2 - 0.15); o.fk = 'star'; o.pose = 'cheer'; o.y = Math.abs(Math.sin(t * 9)) * 1.0; } return o; }
  if (t < T_FIGHT) { if (B) { move(x => [-4.5 + 0.5 * x * 0, lerp(18, 11.5, ss(21.9, 22.6, x))], t); if (o.sp <= 1) o.h = HMA; o.fk = 'scared'; if (t > 22.6) { o.h = FW(Math.PI / 2); o.fk = 'blank'; } return o; }
    o.s = 1; o.l = 4.6; o.h = HMA; o.fk = 'eat1'; o.y = Math.abs(Math.sin(t * 12)) * 0.7; return o; }
  if (t < T_MIKE) { if (B) { move(x => x < 26.35 ? [lerp(FS[0] - 19, FS[0] - 6.4, ss(25.3, 26.2, x)), FS[1] + 3.2] : [lerp(FS[0] - 6.4, FS[0] - 19, ss(26.6, 27.7, x)), FS[1] + 3.2], t); if (o.sp <= 1) o.h = FW(0.5); o.fk = t > 26.3 ? 'happy' : 'calm'; o.pose = t > 26.25 ? 'hold' : null; return o; } o.s = 1; o.l = 4.6; o.h = HMA; return o; }
  if (t < T_WOB) { if (B) { o.s = -4.6; o.l = 9.4; o.h = HMA; o.pose = 'pray'; o.hat = 1; o.fk = 'calm'; if (t > 33.2 && t < 34.3) { o.fk = 'blank'; } return o; }
    o.s = 10.6; o.l = 0.9; o.h = FW(Math.PI - 0.75); o.fat = ss(34.3, 37.5, t); const c = ((t - 34.4) / 0.36) % 1; o.fk = c < 0.45 ? 'eat1' : 'eat0'; o.pose = 'munch'; o.lean = c < 0.3 ? 1 : 0; return o; }
  if (t < T_DIVE) { o.fat = B ? 0 : 1; move(x => runPos(i, x), t); if (o.sp <= 1) { o.h = FW(Math.PI); o.look = 0.5; } o.fk = t < 38.0 ? (B ? 'blank' : 'eat0') : 'scared'; o.pose = t > 38.1 ? 'panic' : null; o.bub = t > 38.1 && t < 39 ? '!' : null; o.bt = t - 38.1; return o; }
  if (t < 52.6) { o.fat = B ? 0 : 1; const p = clamp((t - T_DIVE) / 0.5, 0, 1); const a = runPos(i, T_DIVE); o.s = a[0] + p * 3.5 * 1; o.l = lerp(a[1], (B ? 12 : 8.8), p); o.y = 3 * Math.sin(Math.PI * p); o.h = p < 1 ? HA : HU; o.roll = p < 1 ? p * 6.28 : 0; o.sit = p >= 1 && t < 50.2; o.fk = t < T_DIVE + 0.5 ? 'scared' : t < T_CRASH ? 'swirl' : 'scared'; o.stars = p >= 1 && t < T_CRASH; if (t > T_NOTE) o.fk = 'blank'; if (t > T_CRACK - 0.1 && t < T_CRACK + 0.9) { o.bub = '!'; o.bt = t - T_CRACK + 0.1; } if (p >= 1) o.h = FW(Math.atan2(-o.l, S_END - o.s)); return o; }
  if (t < 57.0) { o.fat = B ? 0 : 1; o.s = S_END + (B ? -3 : 3); o.l = 10.5; o.h = HMA; o.fk = 'blank'; if (t > T_LOOK) { o.look = 1; o.h = HA; } return o; }
  if (t < T_TIM) { o.fat = B ? 0 : 1; if (!B) { o.s = S_END + 7; o.l = 14; o.h = FW(2.29); o.fk = t > T_POUR ? 'happy' : 'calm'; o.look = t < T_POUR ? 1 : 0; return o; } o.s = S_END; o.l = 22; o.h = HA; o.cup = 1; o.white = ss(T_POUR + 0.05, T_POUR + 0.3, t); o.fk = t < T_POUR + 0.15 ? 'star' : t < 59.2 ? 'blink' : 'milk'; o.pose = 'cup'; o.look = t < T_POUR ? 0.6 : 0; if (t < 57.8) o.y = Math.abs(Math.sin(t * 10)) * 0.8; return o; }
  if (B) { o.s = S_END - 1.2; o.l = 9; o.h = FW(0.9); o.white = 1; o.cup = 1; o.fk = t > 60.6 && (t * 1.3) % 1 < 0.12 ? 'blink' : t > 60.5 ? 'blank' : 'milk'; o.pose = t < 60.4 ? 'sip' : 'cupdown'; return o; }
  o.s = S_END + 7.2; o.l = 7.2; o.h = FW(Math.PI / 2 + 0.25); o.fat = 1.25; o.fk = ((t * 2.6) % 1) < 0.5 ? 'eat0' : 'eat1'; if (t > 61.3) o.fk = 'happy'; o.paper = t < 61.25 ? 1 : 0; o.pose = 'munch'; return o;
}
function mike(t) {
  const DOOR = MH - 4.6; const o = { s: DOOR - 12, l: 0, y: 0, h: HU, w: 0, sp: 0, roll: 0, fk: 'happy', pose: 'push', vis: true, fat: 0, chip: 0 };
  const K = [[27.4, -13], [28.15, -3.6], [28.45, -6.5], [28.75, -7.5], [29.1, -3.6], [29.35, -7], [29.65, -8.5], [29.95, -3.4], [30.3, -7.5], [30.8, -7.5]];
  const pos = x => { for (let i = 0; i < K.length - 1; i++) if (x < K[i + 1][0]) return DOOR + lerp(K[i][1], K[i + 1][1], clamp((x - K[i][0]) / (K[i + 1][0] - K[i][0]), 0, 1)); return DOOR - 7.5; };
  if (t < 43.9) { const a = pos(t - 0.03), b = pos(t + 0.03); o.s = pos(t) - 3.4; o.sp = Math.abs(b - a) / 0.06; o.w = t * 16; o.chip = pos(t) + 0.2; o.fk = t < 28.15 ? 'happy' : t < 29 ? 'blank' : t < 30 ? 'angry' : 'sad'; if (t > 30.05) { o.pose = null; o.h = FW(-0.9 + 2.2); } }
  else { const p = ss(44.15, 44.75, t); o.chip = DOOR - 2.9; o.s = DOOR - 6.4; o.l = lerp(0, 11, p); o.sp = p > 0 && p < 1 ? 14 : 0; o.w = t * 17; o.pose = p < 0.01 ? 'push' : p < 1 ? 'panic' : null; o.h = p <= 0 ? (t > 44.0 ? HMU : HU) : p < 1 ? HA : FW(-0.95); o.fk = t < 44.0 ? 'angry' : t < 45.9 ? 'scared' : 'blank'; if (t > 44 && t < 44.6) { o.bub = '!'; o.bt = t - 44; } if (t > 46.1) { o.h = FW(Math.PI / 2 - 0.3); } }
  if (t > 52.6) { o.s = S_END - 9; o.l = 14; o.h = HMA; o.fk = 'blank'; if (t > T_LOOK) { o.look = 1; o.h = HA; } if (t > 57) o.s = S_END - 14; }
  return o;
}
function steve(t) { const o = { s: 21, l: 0, y: 0, h: FW(0.9), w: 0, sp: 0, roll: 0, fk: ((t * 2.2) % 1) < 0.5 ? 'eat0' : 'eat1', pose: 'munch', vis: true, fat: 0, flat: 0 };
  if (t < 40) { o.s = 60; o.l = -40; } if (t > T_STEVE) { o.flat = t < T_POP ? 1 : Math.max(0, 1 - (t - T_POP) / 0.12); o.y = t > T_POP ? 4 * Math.abs(Math.sin(Math.min(1, (t - T_POP) / 0.45) * Math.PI)) : 0; o.fk = 'swirl'; o.pose = t < T_POP ? 'flat' : null; o.stars = 1; o.h = t < T_POP ? FW(Math.PI / 2) : HA; }
  if (t > 52.6) { o.s = S_END + 12; o.l = 16; o.h = HMA; o.fk = 'blank'; o.pose = null; o.y = 0; o.flat = 0; o.stars = 0; if (t > T_LOOK) { o.look = 1; o.h = HA; } } return o; }
function fighter(i, t) { const sg = i === F1 ? -1 : 1; const o = { s: FS[0] + sg * 3.1, l: FS[1], y: 0, h: sg < 0 ? HU : HMU, w: 0, sp: 0, roll: 0, fk: 'angry', pose: 'push', vis: true, fat: 0 };
  if (t < T_FIGHT || t > T_PRAY) { o.s = -60 + sg * 4; o.l = 48; o.pose = null; o.fk = 'calm'; if (t > 52.6) { o.s = S_END + sg * 15; o.l = 20; o.h = HMA; if (t > T_LOOK) { o.look = 1; o.h = HA; } } return o; }
  if (t < 25.15) { o.s += Math.sin(t * 11) * 0.9; } else if (t < 26.95) { const a = t * 13 + (sg > 0 ? Math.PI : 0); o.s = FS[0] + Math.cos(a) * 2.6; o.l = FS[1] + Math.sin(a * 0.7) * 1.2; o.y = 1.2 + Math.sin(a * 1.3) * 2; o.roll = a; o.pose = 'panic'; } else { o.sit = true; o.fk = 'blank'; o.pose = null; o.h = FW(Math.PI - 0.5); o.stars = 1; } return o; }
function priest(t) { const o = { s: 0, l: 5.2, y: t > T_PRAY && t < 38.6 ? 2.4 : 0, h: HA, w: 0, sp: 0, roll: 0, fk: 'happy', pose: 'bless', vis: t > T_PRAY, fat: 0, hat: 1 }; if (t > 37.9) { o.fk = 'scared'; o.pose = 'panic'; } if (t > 38.6) { o.l = 5.2 + (t - 38.6) * 13; o.sp = 13; o.w = t * 17; if (o.l > 34) { o.l = 34; o.sp = 0; } } if (t > 52.6) { o.s = S_END - 16; o.l = 13; o.fk = 'blank'; o.pose = null; o.h = t > T_LOOK ? HA : HMA; o.look = t > T_LOOK ? 1 : 0; } return o; }
function state(i, t) {
  if (i === BOBI || i === TIMI) return hero(i, t); if (i === MIKEI) return mike(t); if (i === STEVEI) return steve(t); if (i === F1 || i === F2) return fighter(i, t); if (i === PRIEST) return priest(t);
  const ft = clamp(t * FPS, 0, NF - 1), f0 = Math.floor(ft), f1 = Math.min(f0 + 1, NF - 1), k = ft - f0; const a = (f0 * N + i) * F_, b = (f1 * N + i) * F_; const far = Math.hypot(SIM[a] - SIM[b], SIM[a + 1] - SIM[b + 1]) > 3; const kk = far ? 0 : k;
  const o = { s: lerp(SIM[a], SIM[b], kk), l: lerp(SIM[a + 1], SIM[b + 1], kk), y: lerp(SIM[a + 2], SIM[b + 2], kk), h: lerpA(SIM[a + 3], SIM[b + 3], kk), w: lerp(SIM[a + 4], SIM[b + 4], kk), sp: SIM[a + 5], st: SIM[a + 6], roll: lerp(SIM[a + 7], SIM[b + 7], kk), fk: null, pose: null, vis: true, fat: 0 };
  const sd = V[i].seed; const st = o.st;
  if (st === 0 || st === 6) { if (D.acts[i] === 'sit' && t < 10.4) { o.sit = true; o.pose = 'bowl'; o.fk = Math.sin(t + sd) > 0.3 ? 'sad' : 'calm'; } else if (D.acts[i] === 'farm' && o.sp < 1 && t < 10) o.pose = 'farm'; }
  if (st === 1) { o.look = 1; o.fk = t > 12 ? 'scared' : 'calm'; if (t > 12.3) o.pose = 'up'; const d = Math.hypot(o.s, o.l); const q = t - T_LAND - d * 0.012; if (q > 0 && q < 0.45) o.y = 2.2 * Math.sin(q / 0.45 * Math.PI); if (q > 0) { o.look = 0; o.pose = null; } }
  if (st === 3 || st === 4) { o.fk = 'swirl'; if (st === 4) { o.sit = true; o.stars = 1; } }
  if (st === 6) o.fk = (t + V[i].blink) % 3.7 < 0.13 ? 'blink' : t > 50 ? 'blank' : 'blank';
  if (st === 5) { o.fk = 'star'; o.pose = 'cheer'; }
  if (st === 8) { const c = (t * 2.4 + sd) % 1; o.fk = c < 0.5 ? 'eat0' : 'eat1'; o.pose = 'munch'; if (o.y < 1) o.y = Math.abs(Math.sin(t * 9 + sd)) * 0.9; }
  if (st === 9) { o.pose = 'pray'; o.hat = 1; o.fk = 'blink'; }
  if (st === 10) { o.hat = 1; o.look = 0.5; o.fk = 'scared'; o.bub = i % 4 === 0 ? '!' : null; o.bt = t - 38.1; }
  if (st === 2) { o.fk = 'scared'; o.pose = 'panic'; }
  if (st === 11) { o.look = 1; o.h = t > 57 ? o.h : HA; o.fk = 'blank'; if (t > 57) { o.look = 0; o.h = FW(Math.atan2((t < T_TIM ? 22 : 7) - o.l, S_END - o.s)); o.fk = t > T_POUR + 0.2 ? 'happy' : 'calm'; if (t > T_POUR + 0.2 && t < T_TIM) o.pose = 'cheer'; } }
  return o;
}

// ---------- text helpers ----------
function txt(s, x, y, size, col, a = 1, lw = null) { octx.save(); octx.globalAlpha = a; octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = lw ?? size * 0.17; octx.strokeStyle = '#22161e'; octx.strokeText(s, x, y); octx.fillStyle = col; octx.fillText(s, x, y); octx.restore(); }
function shadowTxt(s, x, y, size, col) { octx.save(); octx.globalAlpha = 0.35; octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = size * 0.17; octx.strokeStyle = '#000'; octx.strokeText(s, x + 4, y + 8); octx.restore(); txt(s, x, y, size, col); }

// ---------- shots ----------
let FOCUS = V3(0, 0, 0), shakeAmt = 0;
const cam = (pos, look, fov = 38) => { if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); } camera.position.copy(pos); camera.lookAt(look); FOCUS.copy(look); };
const SHOTS = [3.5, 4.7, 5.6, 8.4, 9.9, 12.6, 15.8, 17.3, 18.7, 20.2, 21.3, 24.0, 27.4, 30.8, 33.2, 34.3, 37.6, 39.6, 40.7, 43.9, 47.1, 49.4, 52.6, 54.8, 57.0, 59.6];
function shot(t, st) {
  const i = SHOTS.findIndex(x => t < x), n = i < 0 ? SHOTS.length : i; const a = n ? SHOTS[n - 1] : 0, b = SHOTS[n] ?? TOTAL; const k = (t - a) / (b - a); const c = rollAt(st);
  switch (n) {
    case 0: { const s = c + CR + 8; return cam(SL(s + lerp(17, 15, k), 8.5, 3), SL(s - 4, -1.2, 9), 62); }          // cold open
    case 2: return cam(SL(lerp(-95, -80, k), lerp(190, 165, k), lerp(330, 290, k)), V3(0, 0, 0));                        // establishing
    case 3: return cam(SL(lerp(2, 0, k), lerp(45, 41, k), 14), SL(0, 8, 5.4));                                        // bob + tim soup
    case 4: return cam(SL(-1.2, lerp(38, 34, k), 9), SL(-0.9, 9, 5));                                              // close
    case 5: return cam(SL(8, 50, 4), SL(0, 0, lerp(33, 36, k)), 66);                                                  // hand
    case 6: return cam(SL(-10, lerp(64, 58, ss(12.6, 13.6, t)), 34), SL(0, 3, lerp(14, 8, ss(12.8, 13.7, t))), 42);      // slam
    case 7: return cam(SL(lerp(0.5, -0.5, k), lerp(52, 48, k), 10), SL(0, 18, 6));                                      // turnip
    case 8: return cam(SL(lerp(-6, -2, k), lerp(62, 56, k), 30), SL(0, 2, 7));                                           // ring
    case 9: return cam(SL(lerp(18, 16.5, k), 10.5, 6.5), SL(1, 3.2, 4.2));                                                // lick
    case 10: return cam(SL(0.5, lerp(19, 16, k), 6.5), SL(1, 4.6, 5.0));                                                  // tim star eyes
    case 11: return cam(SL(lerp(-18, -10, k), lerp(64, 56, k), 26), SL(0, 1, 11.5), 42);                                      // rush
    case 12: return cam(SL(FS[0] - 2, FS[1] + lerp(38, 35, k), 13), SL(FS[0] - 1.2, FS[1], 5.4));                             // fight
    case 13: return cam(SL(MH - lerp(32, 30, k), 23, 14), SL(MH - 9, 0, 4.6));                                          // mike
    case 14: return cam(SL(lerp(-14, -6, k), lerp(66, 60, k), lerp(24, 20, k)), SL(0, 6, 12), 42);                         // church
    case 15: return cam(SL(lerp(5, 3.5, k), 1.8, 6.6), SL(-1, 14, 3.6), 50);                                               // prayers
    case 16: return cam(SL(lerp(15, 14, k), lerp(32, 27, k), 8.5), SL(8.8, 0, 5.4));                                         // tim eats the base
    case 17: return cam(SL(lerp(31, 34, k), lerp(45, 47, k), 14), SL(10.5, 0.5, 9), 46);                                     // wobble
    case 18: { const s = c + CR + 7; return cam(SL(s + 25, 11, 12), SL(s - 5, 0, 6), 46); }                               // chase front
    case 19: return cam(SL(lerp(28, 24, k), 40, 23), SL(22, 0, 5.5), 42);                                               // steve
    case 20: return cam(SL(MH - 24, lerp(44, 41, k), 24), SL(MH - 3, 2, 5), 42);                                          // mike's house
    case 21: { const s = Math.min(c + CR + 7, 93); return cam(SL(s + 25, 15, 11), SL(s - 4, 2, 6.5), 46); }                 // dive
    case 22: return cam(SL(S_END + 3, lerp(62, 58, ss(50.3, 52.4, t)), 16), SL(S_END + 0.5, 0, 9.5), 42);                   // crash
    case 23: return cam(SL(S_END - 1, lerp(56, 51.5, k), lerp(21, 19, k)), SL(S_END, 0, 8.2), 42);                          // note
    case 24: return cam(SL(S_END, lerp(50, 46, ss(55.5, 56.6, t)), lerp(50, 47, ss(55.5, 56.6, t))), SL(S_END, 20, 2), 42);  // they look
    case 25: return cam(SL(S_END - 1, 22 + lerp(58, 54, k), 11), SL(S_END - 3, 22, 14), 42);                                  // milk
    default: return cam(SL(S_END + 1.4, lerp(63, 59, k), 12.5), SL(S_END + 0.8, 6, 8.2));                                   // evidence
  }
}

// ---------- overlay ----------
const W_ = '#ffffff', Y_ = '#ffd84a';
const CAP = [
  [0.2, 3.4, [['WHAT IF I DROPPED', W_, 78], ['ONE GIANT COOKIE?', '#ffb45a', 104]]],
  [5.6, 8.3, [['This is BOB. His village', W_, 74], ['only eats TURNIP SOUP', '#b8e04a', 88]]],
  [8.55, 9.8, [['Every. Single.', W_, 84], ['DAY.', '#8fd0ff', 124]]],
  [10.0, 12.4, [['Then a GIANT HAND', Y_, 96], ['came out of the clouds', W_, 78]]],
  [14.1, 15.7, [['It landed right', W_, 84], ['ON THE SOUP', '#b8e04a', 112]]],
  [15.9, 17.2, [['Nobody missed', W_, 84], ['the soup.', '#b8e04a', 104]]],
  [17.5, 18.7, [['At first...', W_, 84], ['nobody moved.', Y_, 100]]], [18.75, 20.15, [['Then TIM', W_, 92], ['LICKED IT', '#ff8aa8', 124]]],
  [21.4, 23.6, [['The whole village', W_, 80], ['LOST ITS MIND', '#ff7a3a', 112]]],
  [24.1, 26.8, [['They went to WAR', W_, 88], ['over ONE crumb', Y_, 100]]],
  [27.5, 29.3, [['Mike tried to take', W_, 80], ['a chip home', Y_, 104]]], [29.4, 30.7, [['It did', W_, 84], ['NOT FIT', '#ff5a3a', 124]]],
  [30.9, 33.0, [['By noon they had', W_, 80], ['A RELIGION', Y_, 124]]],
  [33.3, 34.2, [['Everyone', W_, 84], ['prayed.', Y_, 108]]], [34.35, 35.1, [['Except', W_, 84], ['TIM.', '#7fc8ff', 128]]],
  [35.2, 37.5, [['Tim was eating the part', W_, 74], ['that HELD IT UP', '#ff7a3a', 108]]],
  [38.2, 39.5, [['That was', W_, 84], ['a MISTAKE.', '#ff5a3a', 112]]],
  [42.6, 43.8, [['It ironed', W_, 84], ['STEVE.', '#8ff05a', 128]]],
  [44.9, 47.0, [['Mike finally got cookie', W_, 74], ['IN HIS HOUSE', Y_, 112]]],
  [49.9, 51.15, [['Then it', W_, 84], ['CRACKED OPEN', '#ffb45a', 112]]], [51.2, 52.5, [['with a NOTE', Y_, 108], ['inside.', W_, 84]]],
  [52.9, 54.5, [['It was a', W_, 84], ['FORTUNE COOKIE', '#ffb45a', 108]]],
  [55.0, 56.8, [['And they all looked', W_, 80], ['right at ME.', '#ff5a3a', 112]]],
  [57.1, 59.0, [['So I gave them', W_, 84], ['some MILK.', W_, 120]]],
  [59.8, 61.9, [['And Tim ate', W_, 84], ['THE EVIDENCE.', Y_, 112]]],
];
function nameTag(name, i, st, t, t0, col = '#ffd84a', hh = 7.8) {
  const q = state(i, st); const p = SL(q.s, q.l, q.y + hh).project(camera); if (p.z > 1) return; const x = (p.x + 1) / 2 * SW, y = (1 - p.y) / 2 * SH;
  octx.save(); octx.translate(x, y - 30); const sc = backOut((t - t0) / 0.25) * 0.85; octx.scale(sc, sc); octx.fillStyle = col; octx.strokeStyle = '#22161e'; octx.lineWidth = 6; const w = name.length > 4 ? 115 : 95; octx.beginPath(); octx.roundRect(-w, -34, 2 * w, 68, 34); octx.fill(); octx.stroke();
  octx.beginPath(); octx.moveTo(-14, 32); octx.lineTo(0, 54); octx.lineTo(14, 32); octx.fill(); octx.stroke(); octx.fillRect(-16, 26, 32, 9); txt(name, 0, 2, 48, '#2a1e1e', 1, 0.1); octx.restore();
}
function drawOverlay(t) {
  const st = simTime(t);
  if (t >= COLD && t < CARD) { octx.fillStyle = '#000'; octx.fillRect(0, 0, SW, SH); const k = backOut((t - COLD) / 0.25); octx.save(); octx.translate(SW / 2, SH / 2); octx.scale(k, k); txt('3 HOURS EARLIER...', 0, 0, 84, '#ffffff', 1, 10); octx.restore(); return; }
  const g = octx.createRadialGradient(SW / 2, SH / 2, SH * 0.35, SW / 2, SH / 2, SH * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.3)'); octx.fillStyle = g; octx.fillRect(0, 0, SW, SH);
  if (t > 5.7 && t < 8.3) { nameTag('BOB', BOBI, st, t, 5.7); if (t > 6.5) nameTag('TIM', TIMI, st, t, 6.5, '#7fc8ff'); }
  if (t > 27.5 && t < 28.9) nameTag('MIKE', MIKEI, st, t, 27.5, '#ff9ab8'); if (t > 40.75 && t < T_STEVE + 0.05) nameTag('STEVE', STEVEI, st, t, 40.75, '#8ff0a0');
  for (const [t0, t1, lines] of CAP) { if (t < t0 || t >= t1) continue; lines.forEach(([s, col, size], j) => { const k = (t - t0 - j * 0.12) / 0.25; if (k <= 0) return; const o = t > t1 - 0.12 ? Math.max(0, (t1 - t) / 0.12) : 1; octx.save(); octx.translate(SW / 2, [320, 400][j]); const sc = backOut(k) * o; octx.scale(sc, sc); shadowTxt(s, 0, 0, Math.round(size * 0.76), col); octx.restore(); }); }
  const fl = t > 3.25 && t < COLD ? (t - 3.25) / 0.25 : t >= T_LAND && t < T_LAND + 0.2 ? 0.6 * (1 - (t - T_LAND) / 0.2) : 0; if (fl > 0) { octx.fillStyle = `rgba(255,245,225,${fl})`; octx.fillRect(0, 0, SW, SH); }
  if (t > TOTAL - 0.4) { octx.fillStyle = `rgba(0,0,0,${(t - TOTAL + 0.4) / 0.4})`; octx.fillRect(0, 0, SW, SH); }
}

// ---------- update ----------
const _o = new THREE.Object3D();
let LAST = [];
function update(t, vt) {
  const c = rollAt(t);
  const warm = ss(37.6, 39.5, t) * (1 - ss(52.6, 53.5, t) * 0.4);
  scene.background.copy(C('#8fd3ff')); scene.fog.color.copy(scene.background);
  sun.color.copy(C('#fff4dd')).lerp(C('#ffd9a0'), warm); const dim = ss(11.2, 12.8, t) * (1 - ss(13.7, 13.9, t)); sun.intensity = 2.4 - dim * 0.7; hemi.intensity = 1.6 - dim * 0.25;
  const landed = t >= T_LAND; shakeAmt = 0;
  const quake = (t0, amp, dur) => { const a = t - t0; if (a >= 0 && a < dur) shakeAmt = Math.max(shakeAmt, amp * (1 - a / dur)); };
  quake(T_LAND, 1.6, 0.8); quake(T_CRASH, 1.4, 0.7); quake(T_CRACK + 0.35, 0.8, 0.5); quake(44.8, 0.9, 0.9); quake(T_STEVE, 0.4, 0.4); if (t > 39.6 && t < T_CRASH && vt > COLD) shakeAmt = Math.max(shakeAmt, 0.14);
  // campfire + pot
  fireGroup.visible = !landed; pot.visible = !landed; flames.forEach((f, k) => f.scale.set(1, 0.7 + 0.12 * Math.sin(t * 14 + k * 2), 1)); fireLight.intensity = landed ? 0 : 12; potTurnip.position.y = 5.3 + Math.sin(t * 3) * 0.15;
  splat.forEach((m, j) => { m.visible = landed; const a = j * 2.4, r = 3 + (j % 6) * 2.6; const k = backOut((t - T_LAND - 0.1) / 0.3); m.position.copy(SL(Math.cos(a) * r, Math.sin(a) * r, 0.08)); m.scale.set((1.6 - (j % 3) * 0.4) * k, 0.12, (1.3 + (j % 4) * 0.25) * k); if (t > T_PRAY) m.visible = false; });
  // cookie
  const held = t < T_REL; let cy = CY0, sq = 1;
  if (t < 10.0) cy = 400; else if (held) cy = lerp(103, 38, ss(9.8, 12.2, t)) + Math.sin(t * 3) * 0.6; else if (!landed) cy = lerp(38, CY0, ((t - T_REL) / (T_LAND - T_REL)) ** 2); else { const a = t - T_LAND; sq = 1 - 0.16 * Math.exp(-a * 6) * Math.cos(a * 22); cy = CY0 * 1 - (1 - sq) * 10; }
  const stg = t < 21.9 ? 0 : t < 22.8 ? 1 : t < 35.1 ? 2 : t < 36.4 ? 3 : 4; stages.forEach((m, j) => m.visible = j === stg);
  cookie.visible = t < T_CRACK && t > 9.9; const wob = t > T_WOB && t < T_ROLL + 0.2 ? Math.sin((t - T_WOB) * 11) * 0.05 * ss(T_WOB, T_WOB + 0.4, t) : 0; const ang = c / CR;
  const bump = 4.2 * Math.exp(-(((c - MH + 2) / 8) ** 2)) + 0.5 * Math.exp(-(((c - 21) / 4) ** 2)) + (c > 2 ? Math.abs(Math.sin(ang * 3.5)) * 0.35 : 0); const lift = c > 1 ? ss(0, 6, c) * 1.2 : 0;
  const rb = t > T_CRASH ? -2.2 * Math.sin(Math.min(1, (t - T_CRASH) / 0.35) * Math.PI) * Math.exp(-(t - T_CRASH) * 2) : 0;
  cookie.position.copy(SL(c + rb, 0, cy + bump + lift)); cookie.scale.set(1 / Math.sqrt(sq), sq, 1); spin.rotation.z = ang + wob; cookie.rotation.set(t > 39.6 && t < T_CRASH ? Math.sin(t * 5) * 0.035 : 0, YAW, 0);
  blob.visible = t > 10.8 && !landed; blob.scale.set(3 + ss(10.8, T_LAND, t) * 9, 3 + ss(10.8, T_LAND, t) * 3, 1); blob.material.opacity = 0.35 * ss(10.8, 12.5, t);
  track.visible = c > 1 ; track.scale.set(Math.max(0.1, c), 3.4, 1); track.position.copy(SL(c / 2, 0, 0.07));
  // halves
  const ca = t - T_CRACK; halves.forEach(({ piv, sg }) => { piv.visible = ca >= 0; const k = clamp(ca / 0.5, 0, 1); const fall = k * k * (1 - 0.0) + (k >= 1 ? -0.12 * Math.exp(-(ca - 0.5) * 7) * Math.abs(Math.sin((ca - 0.5) * 12)) : 0); const loc = sg * (2.5 + fall * 7.5); piv.position.copy(SL(S_END - loc, 0, 0.6)); piv.rotation.order = 'YXZ'; piv.rotation.set(0, YAW, -sg * fall * 0.62); });
  // note
  const na = t - T_NOTE; noteG.visible = na > -0.5; if (noteG.visible) { const g = ss(-0.5, 0.1, na), w = backOut(ss(-0.05, 0.75, na)); noteG.position.copy(SL(S_END, 3.1, lerp(5, 9.6, g))); noteG.scale.set(0.85 * Math.max(0.05, 0.08 + w * 0.92), 0.85 * (0.5 + 0.5 * g), 1); const p = noteGeo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setZ(i, Math.sin(x * 0.45 + t * 3) * 0.28); } p.needsUpdate = true; noteMs[0].visible = t < T_TIM; noteMs[1].visible = t >= T_TIM; }
  // religion
  const rel = t >= T_PRAY && t < 38.4; halo.visible = rel; halog.visible = rel && !(t >= 33.2 && t < 34.3); halo.position.set(0, 24 + Math.sin(t * 2) * 0.6, 0); halog.position.copy(SL(0, -5, 11)); halog.material.opacity = 0.55 + 0.12 * Math.sin(t * 3); crate.visible = t >= T_PRAY && t < 40; crate.position.copy(SL(0, 5.2, 1.2)); crate.rotation.y = YAW;
  torches.forEach((g, j) => { g.visible = t >= T_PRAY && t < T_WOB; g.userData.f.scale.y = 1 + 0.2 * Math.sin(t * 15 + j); });
  // hand
  hand.visible = false; hand.scale.setScalar(1); glass.visible = false; stream.visible = false; puddle.visible = false; cloudG.visible = t > 9.0 && t < 15; cloudG.position.set(0, 112, 0);
  if (t > 9.9 && t < 15) { const up = ss(13.0, 14.6, t); setHand(V3(0, (held ? cy : 38) + CR - 4 + up * 90, 0), held ? 0 : 0.55 * ss(T_REL, T_REL + 0.15, t)); }
  if (t > 57 && t < T_TIM) { const inn = ss(57.0, 57.4, t), tl = lerp(2.35, 1.2, ss(57.35, 57.85, t)) + 0.9 * ss(59.3, 59.6, t); setHand(SL(S_END - 6.8 - (1 - inn) * 22, 22, 29.2 + Math.sin(t * 9) * 0.2), 0.12, 0); hand.rotation.z = -tl; hand.scale.setScalar(0.7); glass.visible = true; glass.userData.milk.visible = t < 59.1;
    if (t > T_POUR - 0.15 && t < 59.35) { const top = 25.5, kd = clamp((t - T_POUR + 0.15) / 0.16, 0, 1), ku = ss(59.05, 59.35, t); const y1 = lerp(top, 5.6, kd), y0 = lerp(top, 5.6, ku); stream.visible = y0 - y1 > 0.3; stream.position.copy(SL(S_END, 22, (y0 + y1) / 2)); const w = 1 + 0.08 * Math.sin(t * 40); stream.scale.set(w, Math.max(0.1, y0 - y1), w); } }
  if (t > T_POUR && t < T_TIM) { puddle.visible = true; puddle.position.copy(SL(S_END, 22, 0.1)); const r = ss(T_POUR, 59.4, t) * 8; puddle.scale.set(r, 1, r); }
  if (t >= T_TIM) { puddle.visible = true; puddle.position.copy(SL(S_END - 1.2, 9, 0.1)); puddle.scale.set(2.8, 1, 2.4); }
  // turnip on Bob's head
  headTurnip.visible = t > 15.8 && t < 17.3; if (headTurnip.visible) { const a = t - 16.25; const q = hero(BOBI, t); const top = 6.6; const y = a < 0 ? top + 18 * (-a / 0.45) : top + 1.4 * Math.abs(Math.sin(a * 6)) * Math.exp(-a * 5); headTurnip.position.copy(SL(q.s, q.l, y)); headTurnip.rotation.set(0.15, a * 2, Math.sin(t * 9) * 0.12 * Math.exp(-Math.max(0, a) * 2)); }
  // mike's chip, house
  const M_ = mike(t); mikeChip.visible = t >= T_MIKE && t < 47.2; const sqz = ss(MH - 10.5, MH - 3, c); mikeChip.position.copy(SL(M_.chip || MH - 7, 0, c > MH - 14 ? lerp(2.7, 2.2, sqz) : 2.8)); mikeChip.rotation.set(0, YAW + Math.PI / 2, 0); mikeChip.scale.setScalar(1 - 0); if (c > MH - 16) { mikeChip.position.copy(SL(lerp(MH - 7.5, MH, sqz), 0, lerp(2.7, 3.2, sqz))); mikeChip.scale.set(1, lerp(1, 0.75, sqz), 1); }
  houses.forEach((h, k) => { h.boards.visible = h.eyes.visible = false; h.smoke.forEach((sm, j) => { const ph = (t * 0.45 + j / 3 + k * 0.17) % 1; sm.visible = !(k === D.mikeH && c > MH - 12); sm.position.set(h.chimney.x + Math.sin(ph * 6 + k) * 0.6, h.chimney.y + 1.8 + ph * 5, h.chimney.z); sm.scale.setScalar(0.6 + ph * 1.2); sm.material.opacity = 0.6 * (1 - ph); }); });
  HL.outer.scale.set(1 + 0.18 * sqz, lerp(1, 0.14, sqz), 1 + 0.18 * sqz); let kn = 0; for (const b of [28.15, 29.1, 29.95]) { const a = t - b; if (a >= 0 && a < 0.35) kn = (1 - a / 0.35) * Math.sin(a * 60); } HL.g.rotation.x = kn * 0.05; HL.g.position.z = -Math.abs(kn) * 0.3;
  // fight crumb
  bigCrumb.visible = t >= T_FIGHT && t < T_MIKE; if (bigCrumb.visible) { if (t < 25.15) bigCrumb.position.copy(SL(FS[0] + Math.sin(t * 11) * 0.9, FS[1], 2.6)); else { const a = clamp((t - 25.15) / 0.55, 0, 1); bigCrumb.position.copy(SL(lerp(FS[0], FS[0] - 5, a), FS[1] + 3.2 * a, lerp(2.6, 1.1, a) + Math.sin(a * Math.PI) * 6)); if (t > 26.3) { const q = hero(BOBI, t); const f = V3(Math.cos(q.h), 0, Math.sin(q.h)); bigCrumb.position.copy(SL(q.s, q.l, 3.2)).add(f.multiplyScalar(2)); } } bigCrumb.rotation.set(0.2, t < 25.2 ? 0.3 : 0.3 + Math.min(t, 25.7) * 3, 0); }
  // Tim pours his soup away
  glob.visible = t > 8.75 && t < 9.5; if (glob.visible) { const a = t - 8.75; glob.position.copy(SL(5.4, 10, Math.max(0.2, 3 - a * a * 14))); glob.scale.set(1 + (a > 0.45 ? 1 : 0), a > 0.45 ? 0.3 : 1.2, 1 + (a > 0.45 ? 1 : 0)); }
  // particles
  let ci = 0; BURSTS.forEach(([t0, p, n, v, up, size, cols, life], bi) => { const a = t - t0; if (a < 0 || a > life) return; for (let j = 0; j < n && ci < CRN; j++) { const h1 = HR[(j * 3 + bi * 97) % 1999], h2 = HR[(j * 3 + 1 + bi * 97) % 1999]; const an = HR[(j * 3 + 2 + bi * 97) % 1999] * 6.283; const vr = v * (0.1 + 1.25 * h1), vy = up * (0.1 + 1.15 * h2); const y = p.y + vy * a - 17 * a * a; _o.position.set(p.x + Math.cos(an) * vr * a, Math.max(0.2, y), p.z + Math.sin(an) * vr * a); _o.rotation.set(a * 8 + j, a * 6, 0); _o.scale.setScalar(size * (0.6 + h2 * 0.8) * (a > life - 0.25 ? (life - a) / 0.25 : 1)); _o.updateMatrix(); crumbI.setMatrixAt(ci, _o.matrix); crumbI.setColorAt(ci, cols[j % cols.length]); ci++; } });
  for (let j = ci; j < CRN; j++) crumbI.setMatrixAt(j, ZERO_M); crumbI.instanceMatrix.needsUpdate = true; crumbI.instanceColor.needsUpdate = true;
  let pi = 0; const puff = (x, y, z, s, o, col = '#e8d4b0') => { if (pi >= puffs.length) return; const m = puffs[pi++]; m.visible = true; m.position.set(x, y, z); m.scale.setScalar(s); m.material.opacity = o; m.material.color.set(col); };
  PUFFS.forEach(([t0, p, n, r, s]) => { const a = t - t0; if (a < 0 || a > 1.1) return; for (let j = 0; j < n; j++) { const an = j / n * 6.283 + 0.3; const d = r * (0.45 + (1 - Math.exp(-a * 3.5)) * (0.9 + (j % 3) * 0.2)); puff(p.x + Math.cos(an) * d, 0.8 + a * (1.5 + j % 3), p.z + Math.sin(an) * d, s * (0.6 + a * 0.8), 0.85 * (1 - a / 1.1)); } });
  if (t > 39.3 && t < T_CRASH && !(t > 42.1 && t < 43.9)) for (let j = 0; j < 14; j++) { const a = ((t * 1.6 + j / 14) % 1); const back = c - 3 - a * 13; puff(...SL(back, Math.sin(j * 7.3) * (2 + a * 4), 0.8 + a * 2.5).toArray(), 0.8 + a * 1.6, 0.7 * (1 - a)); }
  if (t >= 25.15 && t < 26.95) for (let j = 0; j < 22; j++) { const a = j * 2.4 + t * 9, el = Math.sin(j * 1.7 + t * 6); puff(...SL(FS[0] + Math.cos(a) * 3.1 * Math.sqrt(1 - el * el * 0.8), FS[1] - 0.6 + Math.sin(a) * 2.2, 2.9 + el * 2.5).toArray(), 1.5 + 0.4 * Math.sin(t * 20 + j), 0.96, '#f4ead4'); }
  for (let j = pi; j < puffs.length; j++) puffs[j].visible = false;
  waves.forEach((r, j) => { const t0 = [T_LAND, T_CRASH, T_LAND + 0.12, 44.85][j]; const a = t - t0; r.visible = a > 0 && a < 0.9; if (!r.visible) return; r.position.copy(j === 1 ? SL(S_END + 8, 0, 0.6) : j === 3 ? SL(MH, 0, 0.6) : V3(0, 0.6, 0)); r.scale.setScalar(6 + a * 60); r.material.opacity = 0.8 * (1 - a / 0.9); });
  // villagers
  let si = 0; const star = (p, s = 1.1) => { if (si >= stars.length) return; const m = stars[si++]; m.visible = true; m.position.copy(p); m.scale.setScalar(s); };
  if (t >= 25.15 && t < 26.95) for (let j = 0; j < 6; j++) { const a = j * 1.05 + t * 5; star(SL(FS[0] + Math.cos(a) * 5.6, FS[1] + 2, 4 + Math.sin(a * 1.3) * 3.8), 1.8); }
  for (let i = 0; i < N; i++) {
    const v = V[i], o = state(i, t); LAST[i] = o; const p = SL(o.s, o.l, o.y); v.root.visible = o.vis !== false; v.root.rotation.order = 'YXZ'; v.root.position.copy(p); v.root.rotation.set(0, Math.PI / 2 - o.h, 0);
    if (o.roll) { v.root.rotation.x = o.roll; v.root.position.y += 1.2 * Math.abs(Math.sin(o.roll / 2)); }
    const base = i === BOBI ? 1.08 : 1; v.root.scale.setScalar(base);
    if (o.flat) { v.root.rotation.x = -Math.PI / 2 * o.flat; v.root.position.y = o.y + 0.5; v.root.scale.set(lerp(1, 1.9, o.flat), lerp(1, 1.5, o.flat), lerp(1, 0.12, o.flat)); }
    const mv = o.sp > 1, ph = o.w, sit = o.sit; const fat = o.fat || 0;
    v.body.position.y = (mv ? Math.abs(Math.sin(ph)) * 0.5 : Math.sin(t * 2.2 + v.seed) * 0.04) - (sit ? 0.6 : 0); v.body.rotation.set(0, 0, 0); const tor = v.body.children[0]; tor.scale.set(1 + fat * 0.45, 1.05 + fat * 0.12, 0.95 + fat * 0.6); v.body.children[1].scale.set(1 + fat * 0.45, 1 + fat * 0.6, 1);
    v.skinMat.color.copy(v.skin0).lerp(MCOL[0], (o.white || 0) * 0.85); v.tunicMat.color.copy(v.tunic0).lerp(MCOL[0], (o.white || 0) * 0.8); v.skinMat.emissive.setRGB(0, 0, 0);
    const [aL, aR] = v.arms; aL.rotation.set(0, 0, 0); aR.rotation.set(0, 0, 0); aL.position.x = -1.1 - fat * 0.35; aR.position.x = 1.1 + fat * 0.35;
    let hx = -0.32 - (o.look || 0) * 0.5, hz = 0;
    switch (o.pose) {
      case 'bowl': aL.rotation.set(-1.15, 0, 0.45); aR.rotation.set(-1.15, 0, -0.45); break;
      case 'look': aL.rotation.x = -0.4; break;
      case 'up': case 'panic': aL.rotation.z = -2.5 + Math.sin(t * 28 + i) * 0.35; aR.rotation.z = 2.5 + Math.sin(t * 28 + i + 1) * 0.35; break;
      case 'cheer': aL.rotation.z = -2.6 + Math.sin(t * 14 + i) * 0.3; aR.rotation.z = 2.6 - Math.sin(t * 14 + i) * 0.3; break;
      case 'munch': { const k = Math.sin(t * 17 + v.seed); aL.rotation.set(-1.7 - k * 0.35, 0, 0.5); aR.rotation.set(-1.7 + k * 0.35, 0, -0.5); v.body.rotation.x = o.lean ? 0.35 : 0.08; break; }
      case 'push': case 'hold': aL.rotation.x = aR.rotation.x = -1.5; v.body.rotation.x = o.pose === 'push' ? 0.22 : 0; break;
      case 'pray': { const b = 0.5 - 0.5 * Math.cos((t - T_PRAY) * 4.74 + (i === BOBI ? 2.4 : 0)); v.body.rotation.x = 0.1 + b * 1.05; v.body.position.y = -0.55; aL.rotation.x = aR.rotation.x = -2.5 + b * 0.5; hx = -0.1; break; }
      case 'bless': aL.rotation.z = -2.2 + Math.sin(t * 3) * 0.2; aR.rotation.z = 2.2 + Math.sin(t * 3) * 0.2; break;
      case 'farm': { const w = Math.sin(t * 4 + v.seed); aR.rotation.x = -0.7 - w * 0.6; aL.rotation.x = -0.4 - w * 0.4; v.body.rotation.x = 0.25 + w * 0.1; break; }
      case 'cup': aR.rotation.z = 2.75; aL.rotation.z = -0.5; break;
      case 'cupdown': aR.rotation.set(-0.5, 0, 1.0); break;
      case 'sip': aR.rotation.set(-2.2, 0, -0.55); hx = -0.5; break;
      case 'flat': aL.rotation.z = -1.5; aR.rotation.z = 1.5; break;
      default: if (o.roll) { aL.rotation.z = -2.2; aR.rotation.z = 2.2; } else if (mv) { aL.rotation.x = Math.sin(ph) * 0.8; aR.rotation.x = -Math.sin(ph) * 0.8; }
    }
    if (bowls[i]) { bowls[i].visible = o.pose === 'bowl' && t < 10.2; bowls[i].rotation.z = i === TIMI ? -ss(8.6, 8.8, t) * 2.4 : 0; if (i === TIMI) bowls[i].position.x = ss(8.6, 8.8, t) * 1.6; }
    if (i === TIMI) { if (o.pose === 'bowl' && t > 8.6) { aR.rotation.set(-1.2, 0, 0.6); hz = 0.12; o.fk = 'happy'; } tongue.visible = o.tongue !== undefined; if (tongue.visible) { tongue.position.set(0, -0.75 + o.tongue * 0.35, 1.45); tongue.rotation.x = 1.35 - o.tongue * 0.9; hx = -0.15 - o.tongue * 0.45; } timPaper.visible = !!o.paper; }
    if (i === BOBI) { cup.visible = !!o.cup; cupMilk.visible = (o.white || 0) > 0.5; cup.rotation.x = Math.PI; }
    if (i === STEVEI) steveCrumb.visible = t > 39.6 && t < T_STEVE;
    hats[i].visible = !!o.hat && t >= T_PRAY && t < 52.6;
    if (v.tool) v.tool.visible = o.pose === 'farm';
    v.feet.forEach((ft, s) => { const lf = mv ? Math.max(0, Math.sin(ph + s * Math.PI)) * 0.6 : 0; ft.position.y = 0.3 + lf + (sit ? 0.15 : 0); ft.position.z = 0.1 + (mv ? Math.sin(ph + s * Math.PI) * 0.45 : 0) + (sit ? 0.9 : 0); ft.visible = o.pose !== 'pray'; });
    let fk = o.fk; if (!fk) fk = ((t + v.seed * 3) % 9 < 1.5 && !mv) ? 'happy' : ((t + v.blink) % 3.7 < 0.13 ? 'blink' : 'calm');
    if (fk === 'blank' && (t + v.blink) % 2.9 < 0.12 && t < T_LOOK - 0.3) fk = 'blink';
    if (v.faceMat.map !== FACES[fk]) { v.faceMat.map = FACES[fk]; v.faceMat.needsUpdate = true; }
    v.head.rotation.set(hx, 0, hz);
    if (o.bub) { v.bub.visible = true; if (v.bub.material.map !== BUB[o.bub]) { v.bub.material.map = BUB[o.bub]; v.bub.material.needsUpdate = true; } const s = 2.6 * backOut(o.bt / 0.25); v.bub.scale.set(s, s, 1); v.bub.position.set(0.8, 7.3, 0); } else v.bub.visible = false;
    if (o.stars) for (let j = 0; j < 3; j++) { const a = t * 4 + j * 2.09; star(V3(p.x + Math.cos(a) * 1.8, o.y + (o.flat ? 2 : sit ? 5.2 : 5.8), p.z + Math.sin(a) * 1.8)); }
  }
  for (let j = si; j < stars.length; j++) stars[j].visible = false;
  hearts.forEach((h, j) => { const a = t - 20.25 - j * 0.1; h.visible = a > 0 && a < 1.2 && t < T_RUSH; if (!h.visible) return; h.position.copy(SL(1 + (j % 2 ? 1 : -1) * (2.6 + (j % 3) * 0.5), 4.6, 4.5 + a * 4)); h.scale.setScalar(1.2 * backOut(a / 0.2)); h.material.opacity = Math.max(0, 1 - a / 1.2); });
}

function hideOccluders(t) {
  const dirty = new Set(); const TR = window.TREEINST;
  TR.forEach(T => { if (T.hidden) { T.parts.forEach(([m, i, mx]) => { m.setMatrixAt(i, mx); dirty.add(m); }); T.hidden = false; } });
  houses.forEach(h => h.outer.visible = true);
  const flush = () => dirty.forEach(m => m.instanceMatrix.needsUpdate = true); if (t >= CARD && t < 5.6) return flush();
  const cp = camera.position.clone(), dir = V3(); camera.getWorldDirection(dir); const FD = cp.distanceTo(FOCUS); const tf = Math.tan(camera.fov * Math.PI / 360);
  // block test: inside the view cone and nearer than the focus
  const blocks = (p, r, frac) => { const v = p.clone().sub(cp); const al = v.dot(dir); if (al < -r || al > FD * frac) return false; const off = v.sub(dir.clone().multiplyScalar(al)).length(); return off < Math.max(4, al * tf * 0.95) + r; };
  houses.forEach((h, k) => { if (t >= 49.4) { const hs = h.base.x * U.x + h.base.z * U.z, hl = h.base.x * A.x + h.base.z * A.z; if (hs > 78 && hs < 135 && hl > 4 && hl < 62) { h.outer.visible = false; return; } }
    if (k === D.mikeH) { if (t < COLD || (t > 37.6 && t < 43.9)) h.outer.visible = false; return; } if (blocks(h.base.clone().setY(4), 6, 0.86)) h.outer.visible = false; });
  TR.forEach(T => { if (blocks(V3(T.x, 6, T.z), 3, 0.95) || Math.hypot(T.x - cp.x, T.z - cp.z) < 24) { T.parts.forEach(([m, i]) => { m.setMatrixAt(i, ZERO_M); dirty.add(m); }); T.hidden = true; } });
  const SN = SHOTS.findIndex(x => t < x) < 0 ? SHOTS.length : SHOTS.findIndex(x => t < x); rock.visible = t >= COLD;
  const keep = [BOBI, TIMI, MIKEI, STEVEI, F1, F2, PRIEST]; const near = { 3: 1, 4: 1, 7: 1, 9: 1, 10: 1, 12: 1, 13: 1, 16: 1, 17: 0, 19: 1, 20: 1, 25: 1, 26: 1 }[SHOTS.findIndex(x => t < x) < 0 ? SHOTS.length : SHOTS.findIndex(x => t < x)];
  V.forEach((v, i) => { if (keep.includes(i)) return; const p = v.root.position.clone().setY(3); const ps = p.x * U.x + p.z * U.z, pl = p.x * A.x + p.z * A.z; if (p.distanceTo(cp) < (SN === 5 ? 45 : [17, 19, 20, 22].includes(SN) ? FD * 0.62 : 11) || (SN === 7 && Math.abs(ps) < 9 && pl > 13 && pl < 30) || (SN === 3 || SN === 4) && pl > 9 && Math.abs(ps) < 14) { v.root.visible = false; return; } if (near) { const q = p.sub(cp); const al = q.dot(dir); if (al > 0 && al < FD * 0.88 && q.sub(dir.clone().multiplyScalar(al)).length() < 3 + al * tf * 0.7) v.root.visible = false; } });
  if ((t > 39.6 && t < 43.9) || t < COLD) { V[MIKEI].root.visible = false; mikeChip.visible = false; }
  flush();
}
window.renderFrame = (f) => {
  const t = f / FPS, st = simTime(t); if (t >= COLD && t < CARD) { drawOverlay(t); return out.toDataURL('image/jpeg', 0.92); }
  update(st, t); shot(t, st); hideOccluders(t);
  if (shakeAmt > 0.02) { camera.position.x += Math.sin(t * 71) * shakeAmt; camera.position.y += Math.sin(t * 53) * shakeAmt; }
  renderer.render(scene, camera); octx.drawImage(renderer.domElement, 0, 0); drawOverlay(t); return out.toDataURL('image/jpeg', 0.92);
};
window.visSet = (f) => { const t = f / FPS, st = simTime(t); update(st, t); shot(t, st); hideOccluders(t); const fr = new THREE.Frustum(); camera.updateMatrixWorld(); fr.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); const sp = (p, r) => fr.intersectsSphere(new THREE.Sphere(p, r)); return { shot: SHOTS.findIndex(x => t < x), h: houses.map((h, k) => !h.outer.visible && sp(h.base, 6) ? k : -1).filter(k => k >= 0), hv: houses.map((h, k) => h.outer.visible && sp(h.base, 6) ? k : -1).filter(k => k >= 0), tr: window.TREEINST.map((T, k) => T.hidden && sp(V3(T.x, 4, T.z), 3) ? k : -1).filter(k => k >= 0), tv: window.TREEINST.map((T, k) => !T.hidden && sp(V3(T.x, 4, T.z), 3) ? k : -1).filter(k => k >= 0) }; };
window.READY = true;
