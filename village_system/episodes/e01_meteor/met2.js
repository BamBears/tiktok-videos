import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const SW = 1080, SH = 1920, FPS = 30;
const D = await (await fetch('met2.json')).json();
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

// ================= METEOR EPISODE =================
const sx3 = x => (x - HC) / 10;
const BOBI = D.bob, TIMI = D.tim;
const NF = D.nf;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerpA = (a, b, k) => { let d = ((b - a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; return a + d * k; };
function VI(i, st) {
  const ft = clamp(st * FPS, 0, NF - 1); const f0 = Math.floor(ft), f1 = Math.min(f0 + 1, NF - 1), a = ft - f0;
  const A = D.frames[f0][i], B = D.frames[f1][i];
  return { x: lerp(A[0], B[0], a), y: lerp(A[1], B[1], a), st: A[2], head: lerpA(A[3], B[3], a), walk: lerp(A[4], B[4], a), spd: A[5], z: lerp(A[6], B[6], a), roll: lerp(A[7], B[7], a) };
}
const vpos = (i, st, y = 0) => { const v = VI(i, st); const [x, z] = P(v.x, v.y); return new THREE.Vector3(x, y, z); };
const C = h => new THREE.Color(h);

// hero looks
V[BOBI].tunic0 = C('#ffcc1a'); V[BOBI].root.scale.setScalar(1.08);
V[TIMI].tunic0 = C('#3a8dde');
// a stray dog? keep focus: just Bob & Tim

// ---------- textures ----------
const starTex = spriteTex((x) => {
  x.fillStyle = '#ffe14a'; x.strokeStyle = '#2a1a22'; x.lineWidth = 7; x.beginPath();
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 22 : 52; x.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); }
  x.closePath(); x.fill(); x.stroke();
});
const glowTex = spriteTex((x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,240,200,1)'); g.addColorStop(0.3, 'rgba(255,170,60,0.8)'); g.addColorStop(1, 'rgba(255,90,20,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });

// ---------- meteors ----------
const M = D.meteors.map(m => ({ t: m[0], p: new THREE.Vector3(sx3(m[1]), 0, sx3(m[2])), s: m[3], house: m[4] }));
const MDIR = new THREE.Vector3(0.55, 1.0, -0.42).normalize();
const rockMat = toon('#4a3b36'), lavaMat = new THREE.MeshBasicMaterial({ color: '#ff7a1a' });
const POOL = 10;
const mpool = [];
for (let i = 0; i < POOL; i++) {
  const g = new THREE.Group();
  const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(1, 1), rockMat); g.add(rock);
  const lava = new THREE.Mesh(new THREE.DodecahedronGeometry(1.08, 0), new THREE.MeshBasicMaterial({ color: '#ff8a2a', transparent: true, opacity: 0.55 })); g.add(lava);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); glow.scale.setScalar(5); g.add(glow);
  scene.add(g);
  const trail = [];
  for (let k = 0; k < 16; k++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    scene.add(s); trail.push(s);
  }
  const smoke = [];
  for (let k = 0; k < 10; k++) { const s = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), new THREE.MeshBasicMaterial({ color: '#6a5a5a', transparent: true, depthWrite: false })); scene.add(s); smoke.push(s); }
  mpool.push({ g, rock, lava, glow, trail, smoke });
}
const warn = [];
for (let i = 0; i < POOL; i++) {
  const r = new THREE.Mesh(new THREE.RingGeometry(0.85, 1, 48), new THREE.MeshBasicMaterial({ color: '#ff3a2a', transparent: true, depthWrite: false, side: THREE.DoubleSide }));
  r.rotation.x = -Math.PI / 2; scene.add(r);
  const d = new THREE.Mesh(new THREE.CircleGeometry(1, 40), new THREE.MeshBasicMaterial({ color: '#ff3a2a', transparent: true, depthWrite: false }));
  d.rotation.x = -Math.PI / 2; scene.add(d);
  warn.push([r, d]);
}
// impact effects pools
const flashes = [], waves = [], chunks = [], puffs = [];
for (let i = 0; i < 12; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), new THREE.MeshBasicMaterial({ color: '#ffd27a', transparent: true, depthWrite: false })); scene.add(s); flashes.push(s); }
for (let i = 0; i < 12; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.05, 6, 64), new THREE.MeshBasicMaterial({ color: '#fff2d0', transparent: true, depthWrite: false })); r.rotation.x = Math.PI / 2; scene.add(r); waves.push(r); }
const chunkGeo = new THREE.DodecahedronGeometry(0.6, 0);
for (let i = 0; i < 260; i++) { const m = new THREE.Mesh(chunkGeo, i % 2 ? toon('#6b4a35') : toon('#3d3330')); m.castShadow = false; scene.add(m); chunks.push(m); }
for (let i = 0; i < 260; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), new THREE.MeshToonMaterial({ color: '#8a7f7f', gradientMap: grad, transparent: true, depthWrite: false })); scene.add(m); puffs.push(m); }
// craters (permanent)
const craters = M.map((m, i) => {
  const g = new THREE.Group(); g.position.copy(m.p);
  const R = 2.6 * m.s;
  const d = new THREE.Mesh(new THREE.CircleGeometry(R, 32), toon('#3a2a22', { polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
  d.rotation.x = -Math.PI / 2; d.position.y = 0.06; g.add(d);
  const glowD = new THREE.Mesh(new THREE.CircleGeometry(R * 0.55, 24), new THREE.MeshBasicMaterial({ color: '#ff7a2a', transparent: true, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 }));
  glowD.rotation.x = -Math.PI / 2; glowD.position.y = 0.08; g.add(glowD);
  for (let k = 0; k < 10; k++) { const a = k / 10 * Math.PI * 2; const r = new THREE.Mesh(chunkGeo, toon('#5a4636')); r.position.set(Math.cos(a) * R, 0.2, Math.sin(a) * R); r.scale.setScalar(0.9 + (k % 3) * 0.3); r.rotation.set(k, k * 2, 0); g.add(r); }
  g.visible = false; scene.add(g);
  return { g, glowD };
});
// burning houses
const burnT = {}; for (const k in D.burn) burnT[+k] = D.burn[k];
const fires = {};
for (const k in burnT) {
  const h = houses[k]; const g = new THREE.Group(); h.outer.add(g);
  const fl = [];
  for (let j = 0; j < 7; j++) {
    const f = new THREE.Mesh(new THREE.ConeGeometry(j % 2 ? 1.1 : 1.6, j % 2 ? 3 : 4.6, 6), j % 3 ? flameMat1 : flameMat2);
    f.position.set(-4 + (j / 6) * 8 + Math.sin(j * 3) * 0.6, 10.2, Math.cos(j * 5) * 2.2); g.add(f); fl.push(f);
  }
  const sm = [];
  for (let j = 0; j < 6; j++) { const s = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), new THREE.MeshBasicMaterial({ color: '#4a4040', transparent: true, depthWrite: false })); g.add(s); sm.push(s); }
  const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); gl.position.set(0, 11, 0); gl.scale.setScalar(22); g.add(gl);
  g.visible = false;
  fires[k] = { g, fl, sm, gl };
}
// stars for dazed villagers + hearts
const stars = []; for (let i = 0; i < 90; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex, depthTest: false })); s.renderOrder = 12; s.scale.setScalar(1.1); scene.add(s); stars.push(s); }
const hearts = []; for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: BUB.heart, depthTest: false, transparent: true })); s.renderOrder = 12; scene.add(s); hearts.push(s); }

// decorative meteors streaking across the sky
const streaks = [];
for (let i = 0; i < 16; i++) {
  const t0 = 10.5 + i * 0.42 + (i % 3) * 0.13;
  const a = R(0, Math.PI * 2);
  const start = new THREE.Vector3(Math.cos(a) * 260, R(110, 190), Math.sin(a) * 260);
  const vel = new THREE.Vector3(-Math.cos(a) * R(120, 170) + R(-40, 40), -R(40, 70), -Math.sin(a) * R(120, 170) + R(-40, 40));
  const sp = []; for (let k = 0; k < 12; k++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); scene.add(s); sp.push(s); }
  streaks.push({ t0, start, vel, sp, dur: 2.2 });
}
// ---------- the big one: rock -> egg -> dragon ----------
const CEN = new THREE.Vector3(sx3(D.fire[0]), 0, sx3(D.fire[1]));
const T_BIG = D.t_big;
const bigRock = new THREE.Group(); scene.add(bigRock);
const shell = [];
for (let k = 0; k < 8; k++) {
  const a = k / 8 * Math.PI * 2;
  const s = new THREE.Mesh(new THREE.DodecahedronGeometry(2.6, 0), rockMat); s.position.set(Math.cos(a) * 2.4, 3.2 + (k % 2) * 1.8, Math.sin(a) * 2.4); s.userData.a = a; s.userData.p0 = s.position.clone(); bigRock.add(s); shell.push(s);
}
const cracks = new THREE.Mesh(new THREE.SphereGeometry(4.6, 18, 12), new THREE.MeshBasicMaterial({ color: '#ffb02a', transparent: true, opacity: 0.0, depthWrite: false })); cracks.position.y = 4; bigRock.add(cracks);
const eggLight = new THREE.PointLight('#ffb04a', 0, 70, 1.4); eggLight.position.set(0, 8, 0); bigRock.add(eggLight);
// egg
const eggG = new THREE.Group(); scene.add(eggG);
const eggMat = toon('#fff2d8');
const eggLow = new THREE.Mesh(new THREE.SphereGeometry(3, 24, 16, 0, Math.PI * 2, Math.PI * 0.45, Math.PI * 0.55), eggMat); eggLow.scale.set(1, 1.35, 1); eggLow.position.y = 3.6; eggG.add(eggLow);
const eggTop = new THREE.Group(); eggG.add(eggTop);
const eggTopM = new THREE.Mesh(new THREE.SphereGeometry(3, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.45), eggMat); eggTopM.scale.set(1, 1.35, 1); eggTop.add(eggTopM); eggTop.position.y = 3.6;
for (let k = 0; k < 9; k++) {
  const sp = new THREE.Mesh(new THREE.SphereGeometry(0.6 + (k % 3) * 0.25, 10, 8), toon(['#ff7aa8', '#5ac0ff', '#8ff05a'][k % 3]));
  const th = 0.3 + (k / 9) * 2.4, ph = k * 2.3;
  const p = new THREE.Vector3(Math.sin(th) * Math.cos(ph) * 3, Math.cos(th) * 3 * 1.35, Math.sin(th) * Math.sin(ph) * 3);
  sp.position.copy(p).multiplyScalar(0.97); sp.scale.set(1, 1, 0.35); sp.lookAt(p.clone().multiplyScalar(2));
  (th < Math.PI * 0.45 ? eggTop : eggG).add(sp); if (th >= Math.PI * 0.45) sp.position.y += 3.6;
}
// dragon
const drag = new THREE.Group(); scene.add(drag);
{
  const g1 = toon('#6fd06a'), belly = toon('#e9f7b0'), horn = toon('#fff0c8'), wing = toon('#9a6ae0', { side: THREE.DoubleSide });
  const body = new THREE.Mesh(new THREE.SphereGeometry(2, 20, 14), g1); body.scale.set(1, 1.1, 1.05); body.position.y = 2.2; drag.add(body);
  const bl = new THREE.Mesh(new THREE.SphereGeometry(1.5, 16, 12), belly); bl.scale.set(1, 1.1, 0.6); bl.position.set(0, 2.1, 1.35); drag.add(bl);
  const head = new THREE.Group(); head.position.set(0, 5.2, 0.4); drag.add(head); drag.userData.head = head;
  const hm = new THREE.Mesh(new THREE.SphereGeometry(2.1, 20, 14), g1); head.add(hm);
  const snout = new THREE.Mesh(new THREE.SphereGeometry(1.25, 16, 12), g1); snout.scale.set(1.2, 0.85, 1); snout.position.set(0, -0.6, 1.7); head.add(snout);
  for (const s of [-1, 1]) {
    const n = new THREE.Mesh(new THREE.SphereGeometry(0.18, 8, 6), toon('#2a4a2a')); n.position.set(s * 0.45, -0.35, 2.85); head.add(n);
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.8, 16, 12), toon('#ffffff')); e.position.set(s * 0.95, 0.45, 1.55); head.add(e);
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.48, 12, 10), toon('#1e1e28')); p.position.set(s * 0.95, 0.42, 2.18); head.add(p);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.17, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffffff' })); hl.position.set(s * 0.95 + 0.18, 0.62, 2.6); head.add(hl);
    const h = new THREE.Mesh(new THREE.ConeGeometry(0.4, 1.4, 8), horn); h.position.set(s * 0.9, 2.0, -0.3); h.rotation.z = -s * 0.3; head.add(h);
    const ch = new THREE.Mesh(new THREE.SphereGeometry(0.35, 8, 6), new THREE.MeshBasicMaterial({ color: '#ff8aa8', transparent: true, opacity: 0.6 })); ch.position.set(s * 1.45, -0.3, 1.25); head.add(ch);
    const wg = new THREE.Group(); wg.position.set(s * 1.4, 3.3, -0.8); drag.add(wg);
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(s * 2.6, 1.6); sh.lineTo(s * 2.2, 0.2); sh.lineTo(s * 2.8, -0.6); sh.lineTo(s * 1.4, -0.4); sh.lineTo(0, -0.6);
    const wm = new THREE.Mesh(new THREE.ShapeGeometry(sh), wing); wg.add(wm); wg.rotation.y = s * 0.5;
    drag.userData['wing' + s] = wg;
    const ft = new THREE.Mesh(new THREE.SphereGeometry(0.7, 10, 8), g1); ft.scale.set(1, 0.6, 1.3); ft.position.set(s * 1.1, 0.35, 0.6); drag.add(ft);
  }
  const tail = new THREE.Mesh(new THREE.ConeGeometry(0.8, 3.4, 10), g1); tail.rotation.x = -1.9; tail.position.set(0, 1.2, -2.6); drag.add(tail);
  for (let k = 0; k < 3; k++) { const sp = new THREE.Mesh(new THREE.ConeGeometry(0.35, 0.8, 6), horn); sp.position.set(0, 4.1 - k * 1.1, -1.7 + k * 0.1); sp.rotation.x = -0.4; drag.add(sp); }
  drag.traverse(o => { if (o.isMesh) o.castShadow = true; });
}
const sneeze = []; for (let i = 0; i < 18; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({ color: i % 2 ? '#ffb02a' : '#ff6a1a', transparent: true, depthWrite: false })); scene.add(s); sneeze.push(s); }

function txt(s, x, y, size, col, a = 1, lw = null) {
  octx.save(); octx.globalAlpha = a;
  octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round';
  octx.lineWidth = lw ?? size * 0.17; octx.strokeStyle = '#22161e'; octx.strokeText(s, x, y);
  octx.fillStyle = col; octx.fillText(s, x, y); octx.restore();
}
function shadowTxt(s, x, y, size, col) { octx.save(); octx.globalAlpha = 0.35; octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = size * 0.17; octx.strokeStyle = '#000'; octx.strokeText(s, x + 4, y + 8); octx.fillStyle = '#000'; octx.fillText(s, x + 4, y + 8); octx.restore(); txt(s, x, y, size, col); }
function rr(x, y, w, h, r) { octx.beginPath(); octx.roundRect(x, y, w, h, r); }
// ---------- timing (60s cut) ----------
const T_CRACK = 43.5, T_BURST = 44.6, T_HATCH = 46.6, T_SNEEZE = 47.8, T_HOP = 48.4, T_SNEEZE2 = 53.5, T_HAIR = 53.75;
const COLD = 3.5, CARD = 4.5;
const simTime = t => t < COLD ? 14.95 + t * 0.06 : t < CARD ? 0 : t;
const P3 = (x, y, h = 0) => { const [a, b] = P(x, y); return new THREE.Vector3(a, h, b); };
const BARP = P3(...D.barrel);
const MIKEI = D.mike, CHOPI = D.chop;

// sad face for Bob
{
  const c = document.createElement('canvas'); c.width = 256; c.height = 160; const x = c.getContext('2d');
  const ink = '#2a1a22'; x.strokeStyle = ink; x.fillStyle = ink; x.lineCap = 'round'; x.lineWidth = 6;
  for (const e of [92, 164]) { x.beginPath(); x.ellipse(e, 76, 11, 13, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(e + 3, 71, 4, 0, 7); x.fill(); x.fillStyle = ink; }
  x.beginPath(); x.moveTo(70, 50); x.lineTo(104, 42); x.stroke(); x.beginPath(); x.moveTo(186, 50); x.lineTo(152, 42); x.stroke();
  x.beginPath(); x.arc(128, 128, 16, 1.15 * Math.PI, 1.85 * Math.PI); x.stroke();
  x.fillStyle = '#8fd0ff'; x.beginPath(); x.moveTo(70, 92); x.quadraticCurveTo(80, 118, 70, 122); x.quadraticCurveTo(60, 118, 70, 92); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; FACES.sad = t;
}

// ---------- props & gags ----------
// boot on Bob's fishing line
const tipObj = new THREE.Object3D(); V[BOBI].tool.children[0].add(tipObj); tipObj.position.set(0, 3, 0);
const boot = new THREE.Group(); scene.add(boot);
{ const bm = toon('#4a3020'); const a = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.7, 0.9), bm); a.position.y = -0.9; boot.add(a);
  const b = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.7, 1.9), bm); b.position.set(0, -1.5, 0.5); boot.add(b);
  const s = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.2, 2.0), toon('#2a1a12')); s.position.set(0, -1.9, 0.5); boot.add(s);
  const w = new THREE.Mesh(new THREE.SphereGeometry(0.3, 8, 6), new THREE.MeshBasicMaterial({ color: '#8fd0ff' })); w.position.set(0.3, -2.4, 0.6); boot.add(w); boot.userData.drip = w; }
const line = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1, 4), new THREE.MeshBasicMaterial({ color: '#ffffff' })); scene.add(line);
// marshmallow stick in Tim's hand
const mstick = new THREE.Group(); V[TIMI].arms[1].add(mstick);
{ const st_ = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 3.4, 5), toon('#8b5a33')); st_.rotation.x = Math.PI / 2; st_.position.set(0, -1.2, 1.6); mstick.add(st_);
  const mm = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.7, 12), toon('#fff8ee')); mm.rotation.x = Math.PI / 2; mm.position.set(0, -1.2, 3.4); mstick.add(mm); mstick.userData.mm = mm;
  const mf = new THREE.Mesh(new THREE.ConeGeometry(0.45, 1.2, 6), flameMat1); mf.position.set(0, -0.5, 3.4); mstick.add(mf); mstick.userData.flame = mf; }
// hair fire on Bob
const hairFire = new THREE.Group(); V[BOBI].head.add(hairFire);
const hfl = [];
for (let j = 0; j < 6; j++) { const f = new THREE.Mesh(new THREE.ConeGeometry(j % 2 ? 0.5 : 0.75, j % 2 ? 1.6 : 2.4, 6), j % 2 ? flameMat2 : flameMat1); f.position.set(Math.cos(j) * 0.7, 1.7, Math.sin(j * 2) * 0.6 - 0.2); hairFire.add(f); hfl.push(f); }
// water barrel
const barrel = new THREE.Group(); barrel.position.copy(BARP); scene.add(barrel);
{ const b = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.0, 3.4, 18), toon('#a8703c')); b.position.y = 1.7; b.castShadow = true; barrel.add(b);
  for (const y of [0.6, 2.8]) { const r = new THREE.Mesh(new THREE.TorusGeometry(2.15, 0.12, 6, 24), toon('#555a66')); r.rotation.x = Math.PI / 2; r.position.y = y; barrel.add(r); }
  const w = new THREE.Mesh(new THREE.CircleGeometry(1.95, 20), toon('#4fb0f0')); w.rotation.x = -Math.PI / 2; w.position.y = 3.25; barrel.add(w); }
const splash = []; for (let i = 0; i < 16; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.35, 8, 6), new THREE.MeshBasicMaterial({ color: '#8fd8ff' })); scene.add(s); splash.push(s); }
const steam = []; for (let i = 0; i < 8; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, depthWrite: false })); scene.add(s); steam.push(s); }
const chopSmoke = []; for (let i = 0; i < 4; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.5, 8, 6), new THREE.MeshBasicMaterial({ color: '#555', transparent: true, depthWrite: false })); scene.add(s); chopSmoke.push(s); }
const landDust = []; for (let i = 0; i < 14; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), new THREE.MeshToonMaterial({ color: '#c8b8a0', gradientMap: grad, transparent: true, depthWrite: false })); scene.add(s); landDust.push(s); }
// when does Bob reach the barrel
let T_DUNK = 60;
for (let f = Math.round(T_SNEEZE2 * FPS); f < NF; f++) { const b = D.frames[f][BOBI]; if (Math.hypot(b[0] - D.barrel[0], b[1] - D.barrel[1]) < 6) { T_DUNK = f / FPS; break; } }
// flying house
const HL = houses[D.hl];
const launchDir = HL.base.clone().sub(P3(...D.launch)).setY(0).normalize();

function gags(st) {
  // boot
  const bootOn = st > 7.85 && st < 10.4;
  boot.visible = bootOn; line.visible = bootOn;
  if (bootOn) {
    tipObj.updateWorldMatrix(true, false);
    const tip = new THREE.Vector3(); tipObj.getWorldPosition(tip);
    const bp = V[BOBI].root.position; const fwd = tip.clone().sub(bp).setY(0).normalize();
    const water = bp.clone().add(fwd.multiplyScalar(7)).setY(-0.6);
    const k = ss(7.9, 8.55, st);
    const hang = tip.clone().add(new THREE.Vector3(0, -1.6 + Math.sin(st * 6) * 0.1, 0));
    boot.position.copy(water.clone().lerp(hang, k)); boot.rotation.set(0, st * 0.8, Math.sin(st * 5) * 0.25);
    boot.userData.drip.position.y = -2.4 - ((st * 2) % 1) * 1.5;
    const mid = tip.clone().add(boot.position).multiplyScalar(0.5); line.position.copy(mid);
    const len = tip.distanceTo(boot.position); line.scale.set(1, len, 1); line.lookAt(tip); line.rotateX(Math.PI / 2);
  }
  // marshmallow
  mstick.visible = st > 32.6 && st < 34.7;
  mstick.userData.flame.visible = st > 34.0;
  mstick.userData.flame.scale.setScalar(0.8 + 0.3 * Math.sin(st * 20));
  mstick.userData.mm.material.color.set(st > 34.0 ? '#5a3a20' : '#fff8ee');
  // hair fire
  hairFire.visible = st > T_HAIR && st < T_DUNK + 0.05;
  hfl.forEach((f, j) => f.scale.set(1, 1 + 0.35 * Math.sin(st * 22 + j * 2), 1));
  // splash + steam at the dunk
  splash.forEach((s, j) => { const a = st - T_DUNK; s.visible = a > 0 && a < 0.9; if (!s.visible) return; const an = j / 16 * Math.PI * 2; s.position.set(BARP.x + Math.cos(an) * (1 + a * 5), 3.4 + a * 9 - 16 * a * a, BARP.z + Math.sin(an) * (1 + a * 5)); });
  steam.forEach((s, j) => { const a = st - T_DUNK - j * 0.25; s.visible = a > 0 && a < 2.2; if (!s.visible) return; s.position.set(BARP.x + Math.sin(j * 2) * 0.8, 4 + a * 3.5, BARP.z + Math.cos(j * 3) * 0.8); s.scale.setScalar(0.6 + a * 0.9); s.material.opacity = 0.8 * (1 - a / 2.2); });
  // chopper's hair is smoking
  const ch = V[CHOPI].root.position;
  chopSmoke.forEach((s, j) => { const a = ((st - 25.9) * 0.7 + j / 4) % 1; s.visible = st > 25.9; if (!s.visible) return; s.position.set(ch.x + Math.sin(j * 2 + st) * 0.4, 5.6 + a * 3.5, ch.z); s.scale.setScalar(0.5 + a * 1.2); s.material.opacity = 0.7 * (1 - a); });
  // flying house
  const la = st - 23.2;
  if (la > 0) {
    const p = Math.min(1, la / 1.25);
    HL.outer.position.copy(HL.base).add(launchDir.clone().multiplyScalar(30 * p)).setY(38 * Math.sin(Math.PI * p));
    HL.outer.rotation.set(launchDir.z * (p < 1 ? p * 4.2 : 0.35), HL.outer.userData.ry ?? (HL.outer.userData.ry = HL.outer.rotation.y), -launchDir.x * (p < 1 ? p * 4.2 : 0.35));
    HL.outer.rotation.y = HL.outer.userData.ry + p * 1.3;
  }
  landDust.forEach((s, j) => { const a = st - 24.45; s.visible = a > 0 && a < 1.6; if (!s.visible) return; const an = j / 14 * Math.PI * 2; const c = HL.base.clone().add(launchDir.clone().multiplyScalar(30)); s.position.set(c.x + Math.cos(an) * (5 + a * 9), 1 + a * 2, c.z + Math.sin(an) * (5 + a * 9)); s.scale.setScalar(1.5 + a * 2); s.material.opacity = 0.8 * (1 - a / 1.6); });
}

// Bob dunked in the barrel (overrides his pose)
function dunkPose(st) {
  if (st < T_DUNK) return;
  const v = V[BOBI]; const a = st - T_DUNK;
  const k = Math.min(1, a / 0.3);
  v.root.position.set(BARP.x, lerp(3.5, 6.2, k) + (a < 0.3 ? Math.sin(k * Math.PI) * 2.5 : 0), BARP.z);
  v.root.rotation.set(Math.PI * k, v.root.rotation.y, 0);
  v.feet.forEach((ft, s) => { ft.visible = true; ft.scale.set(1.5, 1.05, 1.9); ft.position.y = 0.2 - Math.max(0, Math.sin(st * 14 + s * Math.PI)) * 0.9; ft.position.x = (s ? 0.75 : -0.75) + Math.sin(st * 14 + s * Math.PI) * 0.35; ft.position.z = Math.sin(st * 14 + s * Math.PI) * 0.6; });
  v.arms.forEach(ar => ar.rotation.set(0, 0, 0));
  v.bub.visible = false;
}

// ---------- shots (hard cuts) ----------
let FOCUS = new THREE.Vector3();
function bobFace(st) { return VI(BOBI, st).head; }
function camSet(pos, look) { camera.position.copy(pos); camera.lookAt(look); FOCUS.copy(look); }
function orbit(target, dist, pitchDeg, yawDeg) {
  const p = pitchDeg * Math.PI / 180, y = yawDeg * Math.PI / 180;
  const h = Math.sin(p) * dist, r = Math.cos(p) * dist;
  camSet(new THREE.Vector3(target.x + Math.sin(y) * r, target.y + h, target.z + Math.cos(y) * r), target);
}
const faceYaw = h => Math.atan2(Math.cos(h), Math.sin(h)) * 180 / Math.PI;
const mTim = M.find(m => Math.abs(m.t - D.t_hit) < 0.01);
const yawOf = v => Math.atan2(v.x, v.z) * 180 / Math.PI;
const DV = new THREE.Vector3(D.dive[0], 0, D.dive[1]);
const routeDirAt = st => { const a = vpos(BOBI, st), b = vpos(BOBI, st + 0.4); const d = b.sub(a).setY(0); return d.length() > 0.1 ? d.normalize() : DV.clone(); };
const ROUTE29 = routeDirAt(29.0);
const TIMTRIP = vpos(TIMI, 29.6);
const MARSH = P3(...D.marsh), HM = houses[D.hm].base.clone();
const SHOTS = [3.5, 4.5, 5.6, 7.9, 10.3, 12.2, 14.3, 15.9, 19.6, 23.0, 25.6, 27.4, 29.3, 31.6, 35.4, 40.4, 43.6, 46.6, 49.3, 53.3, 56.0];
function shot(t, st) {
  const fovWant = t < COLD ? 70 : (t >= 10.3 && t < 12.2 ? 60 : 38);
  if (camera.fov !== fovWant) { camera.fov = fovWant; camera.updateProjectionMatrix(); }
  const bob = vpos(BOBI, st), tim = vpos(TIMI, st);
  const NE = new THREE.Vector3(0.55, 0, -0.42).normalize();
  if (t < COLD) { const k = t / COLD; const mid = bob.clone().lerp(tim, 0.5);
    const cp = mid.clone().add(NE.clone().multiplyScalar(-lerp(22, 19, k))).add(new THREE.Vector3(0, 9, 0));
    camSet(cp, cp.clone().add(NE.clone().multiplyScalar(30)).add(new THREE.Vector3(0, 1.5, 0))); FOCUS.copy(mid); return; }
  if (t < 5.6) { const k = (t - CARD) / 1.1; orbit(new THREE.Vector3(0, 0, 0), lerp(540, 430, k), 62, -20 + 6 * k); return; }
  if (t < 7.9) { const k = (t - 5.6) / 2.3; const mid = bob.clone().lerp(tim, 0.5).add(new THREE.Vector3(0, 4.5, 0)); orbit(mid, lerp(34, 29, k), 26, faceYaw(bobFace(st)) - 15 + 10 * k); return; }
  if (t < 10.3) { const k = (t - 7.9) / 2.4; orbit(bob.clone().add(new THREE.Vector3(0, 7.5, 0)).add(new THREE.Vector3(Math.cos(bobFace(st)), 0, Math.sin(bobFace(st))).multiplyScalar(4)), lerp(32, 28, k), 16, faceYaw(bobFace(st)) + 50); return; }
  if (t < 12.2) { const k = (t - 10.3) / 1.9; const mid = bob.clone().lerp(tim, 0.5);
    camSet(mid.clone().add(NE.clone().multiplyScalar(-16)).add(new THREE.Vector3(0, 6, 0)), mid.clone().add(NE.clone().multiplyScalar(60)).add(new THREE.Vector3(0, lerp(26, 32, k), 0))); return; }
  if (t < 14.3) { const k = (t - 12.2) / 2.1; orbit(CEN.clone().add(new THREE.Vector3(0, 3, 0)), lerp(40, 34, k), 24, 35 + 10 * k); return; }
  if (t < 15.9) { const k = (t - 14.3) / 1.6; const tgt = mTim.p.clone().add(DV.clone().multiplyScalar(4)).add(new THREE.Vector3(0, 2.5, 0));
    orbit(tgt, lerp(40, 36, k), 26, Math.atan2(-DV.z, DV.x) * 180 / Math.PI + 190); return; }
  if (t < 19.6) { const k = (t - 15.9) / 3.7; orbit(bob.clone().lerp(tim, 0.5).add(new THREE.Vector3(0, 1, 0)), lerp(27, 23, k), 72, faceYaw(bobFace(st)) + 180); return; }
  if (t < 22.4) { const k = (t - 19.6) / 2.8; orbit(new THREE.Vector3(18, 0, 22), lerp(215, 190, k), 54, 18 + 16 * k); return; }
  if (t < 25.6) { const k = (t - 22.4) / 3.2; const perp = new THREE.Vector3(-launchDir.z, 0, launchDir.x);
    const c = HL.base.clone().add(launchDir.clone().multiplyScalar(10)).add(new THREE.Vector3(0, 16, 0));
    camSet(c.clone().add(perp.clone().multiplyScalar(lerp(100, 94, k))).add(new THREE.Vector3(0, 30, 0)).add(launchDir.clone().multiplyScalar(-20)), c); return; }
  if (t < 27.4) { const k = (t - 25.6) / 1.8; const ch = vpos(CHOPI, st); const h = VI(CHOPI, st).head;
    orbit(ch.clone().add(new THREE.Vector3(0, 4, 0)), lerp(26, 21, k), 24, faceYaw(h) - 30); return; }
  if (t < 29.3) { const h = bobFace(st); const fwd = new THREE.Vector3(Math.cos(h), 0, Math.sin(h));
    camSet(bob.clone().add(fwd.clone().multiplyScalar(-26)).add(new THREE.Vector3(0, 20, 0)), bob.clone().add(fwd.clone().multiplyScalar(16)).add(new THREE.Vector3(0, 1, 0))); return; }
  if (t < 31.6) { const k = (t - 29.3) / 2.3; const perp = new THREE.Vector3(-ROUTE29.z, 0, ROUTE29.x);
    const c = TIMTRIP.clone().add(ROUTE29.clone().multiplyScalar(3)).add(new THREE.Vector3(0, 2, 0));
    camSet(c.clone().add(perp.clone().multiplyScalar(lerp(26, 23, k))).add(new THREE.Vector3(0, 12, 0)), c); return; }
  if (t < 35.4) { const k = (t - 31.6) / 3.8; const toH = HM.clone().sub(MARSH).setY(0).normalize(); const perp = new THREE.Vector3(-toH.z, 0, toH.x);
    const c = MARSH.clone().add(toH.clone().multiplyScalar(2)).add(new THREE.Vector3(0, 4, 0));
    camSet(c.clone().add(perp.clone().multiplyScalar(lerp(38, 33, k))).add(toH.clone().multiplyScalar(-14)).add(new THREE.Vector3(0, 18, 0)), c); return; }
  if (t < 40.4) { const toC = CEN.clone().sub(bob).setY(0).normalize(); const perp = new THREE.Vector3(-toC.z, 0, toC.x);
    camSet(bob.clone().add(toC.clone().multiplyScalar(-24)).add(perp.clone().multiplyScalar(6)).add(new THREE.Vector3(0, 27, 0)), CEN.clone().add(new THREE.Vector3(0, lerp(34, 4, ss(37.6, 39.2, t)), 0))); return; }
  if (t < 43.6) { const k = (t - 40.4) / 3.2; const toB = bob.clone().sub(CEN).setY(0).normalize(); orbit(CEN.clone(), lerp(95, 75, k), 58, yawOf(toB) + 25); return; }
  const bR = vpos(BOBI, Math.min(st, T_SNEEZE2));
  const toC = CEN.clone().sub(bR).setY(0).normalize(); const perp = new THREE.Vector3(-toC.z, 0, toC.x);
  if (t < 46.6) { const k = (t - 43.6) / 3;
    camSet(bR.clone().add(toC.clone().multiplyScalar(-lerp(17, 15, k))).add(perp.clone().multiplyScalar(6)).add(new THREE.Vector3(0, lerp(17, 15, k), 0)), CEN.clone().add(new THREE.Vector3(0, 4, 0))); return; }
  const mid = bR.clone().lerp(CEN, 0.5).add(new THREE.Vector3(0, 3.5, 0));
  if (t < 49.3) { const k = (t - 46.6) / 2.7; camSet(mid.clone().add(perp.clone().multiplyScalar(lerp(30, 27, k))).add(new THREE.Vector3(0, 19, 0)), mid); return; }
  const mid2 = bR.clone().lerp(drag.position, 0.5).add(new THREE.Vector3(0, 3.5, 0));
  if (t < 53.3) { const k = (t - 49.3) / 4; camSet(mid2.clone().add(perp.clone().multiplyScalar(-lerp(26, 21, k))).add(new THREE.Vector3(0, 7, 0)).add(toC.clone().multiplyScalar(-6)), mid2.clone().add(new THREE.Vector3(0, 1, 0))); return; }
  if (t < 56.0) { const k = (t - 53.3) / 2.7; const c = bR.clone().lerp(BARP, 0.5).add(new THREE.Vector3(0, 3, 0)); const ax = BARP.clone().sub(bR).setY(0).normalize(); const pp = new THREE.Vector3(-ax.z, 0, ax.x);
    const side = pp.dot(drag.position.clone().sub(c)) > 0 ? -1 : 1;
    camSet(c.clone().add(pp.clone().multiplyScalar(side * lerp(30, 27, k))).add(new THREE.Vector3(0, lerp(46, 42, k), 0)), c); return; }
  { const k = (t - 56) / 4; const tm = vpos(TIMI, st); const away = BARP.clone().sub(tm).setY(0).normalize();
    const c = BARP.clone().lerp(tm, 0.3).add(new THREE.Vector3(0, 4, 0));
    camSet(BARP.clone().add(away.clone().multiplyScalar(lerp(16, 14, k))).add(new THREE.Vector3(-away.z, 0, away.x).multiplyScalar(5)).add(new THREE.Vector3(0, lerp(14, 13, k), 0)), c); }
}

// ---------- overlay ----------
const CAP = [
  [0.2, 3.4, [['WHAT IF IT RAINED', '#ffffff', 74], ['METEORS?', '#ff8a3a', 124]]],
  [5.0, 8.4, [['This is BOB.', '#ffd84a', 96], ['He just wanted to fish.', '#ffffff', 76]]],
  [8.6, 10.2, [["It wasn't", '#ffffff', 84], ['going great.', '#8fd0ff', 104]]],
  [10.5, 12.2, [['Then the sky', '#ffffff', 84], ['CAUGHT FIRE', '#ff6a3a', 116]]],
  [12.3, 14.2, [['At first...', '#ffffff', 84], ['nobody moved.', '#ffd84a', 100]]],
  [14.4, 17.0, [['His best friend froze.', '#ffffff', 76], ["Bob DIDN'T.", '#ffd84a', 112]]],
  [20.0, 23.0, [['The whole village', '#ffffff', 80], ['BURNING', '#ff5a3a', 124]]],
  [23.5, 25.6, [["Mike's house left...", '#ffffff', 80], ['without MIKE', '#ffd84a', 108]]],
  [25.9, 27.4, [['This guy', '#ffffff', 84], ['DID NOT CARE', '#8ff05a', 112]]],
  [29.5, 31.5, [['Tim was not', '#ffffff', 84], ['built for this', '#ffd84a', 100]]],
  [32.6, 35.3, [['Tim stopped to roast', '#ffffff', 78], ['A MARSHMALLOW', '#ffd84a', 108]]],
  [35.4, 38.9, [['Then the BIGGEST one', '#ffffff', 80], ['came down...', '#ff8a3a', 100]]],
  [41.5, 43.4, [['Everyone held', '#ffffff', 84], ['their breath', '#c4b4ff', 100]]],
  [43.8, 45.1, [["But it wasn't", '#ffffff', 84], ['a meteor...', '#ff8a3a', 100]]],
  [45.1, 46.7, [['It was an', '#ffffff', 84], ['EGG.', '#8ff05a', 140]]],
  [50.4, 52.2, [['Bob has a', '#ffffff', 84], ['NEW PET', '#ff7aa8', 128]]],
  [52.3, 53.9, [['One small', '#ffffff', 84], ['PROBLEM', '#ff5a3a', 124]]],
  [56.6, 60.1, [['Still working on', '#ffffff', 80], ['THE TRAINING', '#8ff05a', 116]]],
];
function nameTag(name, idx, st, t, t0, col = '#ffd84a') {
  const p = vpos(idx, st, 7.8).project(camera);
  if (p.z > 1) return;
  const x = (p.x + 1) / 2 * SW, y = (1 - p.y) / 2 * SH;
  const k = (t - t0) / 0.25;
  octx.save(); octx.translate(x, y - 30); const sc = backOut(k) * 0.85; octx.scale(sc, sc);
  octx.fillStyle = col; octx.strokeStyle = '#22161e'; octx.lineWidth = 6; rr(-95, -34, 190, 68, 34); octx.fill(); octx.stroke();
  octx.beginPath(); octx.moveTo(-14, 32); octx.lineTo(0, 54); octx.lineTo(14, 32); octx.fill(); octx.stroke();
  octx.fillStyle = col; octx.fillRect(-16, 26, 32, 9);
  txt(name, 0, 2, 48, '#2a1e1e', 1, 0.1); octx.restore();
}
function drawOverlay(t) {
  const st = simTime(t);
  if (t >= COLD && t < CARD) {
    octx.fillStyle = '#000'; octx.fillRect(0, 0, SW, SH);
    const k = (t - COLD) / 0.25; octx.save(); octx.translate(SW / 2, SH / 2); octx.scale(backOut(k), backOut(k));
    txt('3 HOURS EARLIER...', 0, 0, 78, '#ffffff', 1, 10); octx.restore(); return;
  }
  for (const [t0, t1, lines] of CAP) {
    if (t < t0 || t >= t1) continue;
    const ys = [320, 395];
    lines.forEach(([s, col, size], j) => {
      const k = (t - t0 - j * 0.12) / 0.25; if (k <= 0) return;
      const o = t > t1 - 0.12 ? Math.max(0, (t1 - t) / 0.12) : 1;
      octx.save(); octx.translate(SW / 2, ys[j]); const sc = backOut(k) * o; octx.scale(sc, sc);
      shadowTxt(s, 0, 0, Math.round(size * 0.7), col); octx.restore();
    });
  }
  if (t > 5.7 && t < 7.9) { nameTag('BOB', BOBI, st, t, 5.7); if (t > 6.3) nameTag('TIM', TIMI, st, t, 6.3, '#7fc8ff'); }
  if (t > 22.5 && t < 23.25) nameTag('MIKE', MIKEI, st, t, 22.5, '#ff9ab8');
  const fl = Math.max(t > 3.25 && t < COLD ? (t - 3.25) / 0.25 : 0, t >= T_BIG && t < T_BIG + 0.5 ? 1 - (t - T_BIG) / 0.5 : 0);
  if (fl > 0) { octx.fillStyle = `rgba(255,245,225,${fl})`; octx.fillRect(0, 0, SW, SH); }
  if (t < 0.2) { octx.fillStyle = `rgba(0,0,0,${1 - t / 0.2})`; octx.fillRect(0, 0, SW, SH); }
  if (t > 59.5) { octx.fillStyle = `rgba(0,0,0,${(t - 59.5) / 0.5})`; octx.fillRect(0, 0, SW, SH); }
  const g = octx.createRadialGradient(SW / 2, SH / 2, SH * 0.35, SW / 2, SH / 2, SH * 0.75);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.35)'); octx.fillStyle = g; octx.fillRect(0, 0, SW, SH);
}
// ---------- update ----------
const SKY = [[0, C('#8fd3ff')], [10.4, C('#8fd3ff')], [11.8, C('#ff8a5c')], [15, C('#d4553a')], [39.0, C('#9a3448')], [40.5, C('#5b3a6e')], [61, C('#4a3368')]];
function skyAt(t) { let i = 0; while (i < SKY.length - 2 && t > SKY[i + 1][0]) i++; const a = SKY[i], b = SKY[i + 1]; return a[1].clone().lerp(b[1], ss(a[0], b[0], t)); }
let shakeAmt = 0;
function update(st, t) {
  const doom = ss(10.4, 12.3, st), dusk = ss(39, 40.5, st);
  scene.background.copy(skyAt(st)); scene.fog.color.copy(scene.background);
  sun.intensity = lerp(2.4, 1.7, doom) * lerp(1, 0.7, dusk);
  sun.color.copy(C('#fff4dd')).lerp(C('#ffb07a'), doom).lerp(C('#c8a0ff'), dusk);
  hemi.intensity = lerp(1.6, 1.25, doom) * lerp(1, 0.75, dusk);
  hemi.color.copy(C('#ffffff')).lerp(C('#ffc0a0'), doom).lerp(C('#b0a0e0'), dusk);
  water.material.color.copy(C('#3ea7f2')).lerp(C('#c0603a'), doom * 0.45).lerp(C('#3a3c7a'), dusk);
  winMat.emissiveIntensity = dusk * 1.2;
  fireGroup.visible = st < T_BIG;
  flames.forEach((f, k) => { const s = 1 + 0.15 * Math.sin(st * 14 + k * 2); f.scale.set(1, s, 1); });
  fireLight.intensity = st < T_BIG ? 20 : 0;
  // meteors in flight
  let pi = 0; shakeAmt = 0;
  const active = M.filter(m => st > m.t - D.fall && st < m.t);
  mpool.forEach((p, i) => {
    const m = active[i]; p.g.visible = !!m;
    p.trail.forEach(s => s.visible = !!m);
    if (!m) return;
    const isBig = m.s > 2;
    const k = (st - (m.t - D.fall)) / D.fall;
    const L = isBig ? 330 : 280;
    const pos = m.p.clone().add(MDIR.clone().multiplyScalar(L * (1 - k))).add(new THREE.Vector3(0, 1.5 * m.s, 0));
    p.g.position.copy(pos); const rs = 2.4 * m.s * (isBig ? 1.15 : 1); p.g.scale.setScalar(rs);
    p.rock.rotation.set(st * 3 + i, st * 2, 0); p.lava.rotation.copy(p.rock.rotation);
    p.glow.scale.setScalar(5.5);
    p.trail.forEach((s, j) => {
      const d = (j + 1) * 1.7 * rs;
      s.position.copy(pos).add(MDIR.clone().multiplyScalar(d));
      const f = 1 - j / 16; s.scale.setScalar(rs * 3.2 * f + 0.8);
      s.material.opacity = 0.9 * f; s.material.color.setRGB(1, 0.55 + 0.45 * f, 0.3 * f);
    });
  });
  warn.forEach(([r, d], i) => { const m = M.filter(m => st > m.t - 1.2 && st < m.t)[i]; r.visible = d.visible = !!m; if (!m) return;
    const k = 1 - (m.t - st) / 1.2; const R = 2.8 * m.s * (1 + 0.15 * Math.sin(st * 20));
    r.scale.setScalar(R); d.scale.setScalar(R * k); r.position.copy(m.p).setY(0.15); d.position.copy(m.p).setY(0.12);
    r.material.opacity = 0.9; d.material.opacity = 0.35; });
  streaks.forEach(S => { const a = st - S.t0; const on = a > 0 && a < S.dur && st < 38;
    S.sp.forEach((sp, k) => { sp.visible = on; if (!on) return; const tt = Math.max(0, a - k * 0.025); sp.position.copy(S.start).add(S.vel.clone().multiplyScalar(tt)); const f = 1 - k / 12; sp.scale.setScalar(9 * f + 2); sp.material.color.setRGB(1, 0.55 + 0.45 * f, 0.3 * f); sp.material.opacity = f; }); });
  // impacts
  let fi = 0, wi = 0, ci = 0, pfi = 0;
  M.forEach((m, mi) => {
    const a = st - m.t;
    craters[mi].g.visible = a >= 0; if (a >= 0) craters[mi].glowD.material.opacity = Math.max(0.15, 1 - a / 4);
    if (a < 0 || a > 3) return;
    const big = m.s > 2;
    const sc = big ? 2.2 : 1;
    if (a < 0.5 && fi < flashes.length) { const s = flashes[fi++]; s.visible = true; s.position.copy(m.p); s.scale.setScalar((2 + a * 30) * m.s * 0.6 * sc); s.material.opacity = 1 - a / 0.5; }
    if (a < 1.0 && wi < waves.length) { const r = waves[wi++]; r.visible = true; r.position.copy(m.p).setY(0.5); r.scale.setScalar(2 + a * 45 * m.s * 0.5 * sc); r.material.opacity = 1 - a; }
    if (a < 1.4) for (let j = 0; j < (big ? 40 : 14) && ci < chunks.length; j++) {
      const c = chunks[ci++]; const an = j * 2.39 + mi; const v = (8 + (j % 5) * 3) * (big ? 1.1 : 1); const vy = 14 + (j % 4) * 5;
      const tt = Math.min(a, 1.4);
      c.visible = true; c.position.set(m.p.x + Math.cos(an) * v * tt, Math.max(0.3, vy * tt - 16 * tt * tt), m.p.z + Math.sin(an) * v * tt);
      c.rotation.set(tt * 8 + j, tt * 6, 0); c.scale.setScalar(big ? 1.6 : m.s);
    }
    for (let j = 0; j < (big ? 12 : 8) && pfi < puffs.length; j++) {
      const s = puffs[pfi++]; const an = j * 1.7 + mi; const r = (2 + a * 6) * m.s * (big ? 1.3 : 1);
      s.visible = true; s.position.set(m.p.x + Math.cos(an) * r, 1 + a * (3 + (j % 3)) * m.s, m.p.z + Math.sin(an) * r);
      s.scale.setScalar((1.5 + a * 2.2) * m.s * (big ? 0.7 : 1)); s.material.opacity = Math.max(0, 0.75 * (1 - a / 3));
    }
    if (a < 0.8) {
      const d = camera.position.distanceTo(m.p);
      shakeAmt = Math.max(shakeAmt, (1 - a / 0.8) * m.s * 60 / Math.max(30, d));
    }
  });
  for (let j = fi; j < flashes.length; j++) flashes[j].visible = false;
  for (let j = wi; j < waves.length; j++) waves[j].visible = false;
  for (let j = ci; j < chunks.length; j++) chunks[j].visible = false;
  for (let j = pfi; j < puffs.length; j++) puffs[j].visible = false;
  // houses on fire
  houses.forEach((h, k) => {
    h.boards.visible = false; h.eyes.visible = false;
    const bt = burnT[k];
    const burning = bt !== undefined && st >= bt;
    h.smoke.forEach((sm, j) => { const ph = (st * 0.45 + j / 3 + k * 0.17) % 1; sm.visible = st < 10.4; sm.position.set(h.chimney.x + Math.sin(ph * 6 + k) * 0.6, h.chimney.y + 1.8 + ph * 5, h.chimney.z); sm.scale.setScalar(0.6 + ph * 1.2); sm.material.opacity = 0.6 * (1 - ph); });
    const hit = bt !== undefined ? Math.max(0, 1 - Math.abs(st - bt) / 0.6) : 0;
    h.g.position.x = Math.sin(st * 70 + k) * 0.6 * hit; h.g.rotation.z = burning ? 0.06 : 0;
    if (fires[k]) {
      const F = fires[k]; F.g.visible = burning;
      if (burning) {
        const a = st - bt;
        F.fl.forEach((f, j) => { const s = Math.min(1, a * 2) * (1 + 0.25 * Math.sin(st * 13 + j * 2)); f.scale.set(s, s * (1 + 0.2 * Math.sin(st * 17 + j)), s); });
        F.sm.forEach((s, j) => { const ph = (st * 0.5 + j / 6 + k * 0.3) % 1; s.position.set(Math.sin(j * 2 + st) * 2, 12 + ph * 16, Math.cos(j * 3) * 1.5); s.scale.setScalar(1.5 + ph * 3.5); s.material.opacity = 0.65 * (1 - ph); });
        F.gl.material.opacity = 0.75 + 0.15 * Math.sin(st * 9 + k);
      }
    }
  });
  // big rock / egg / dragon
  const landed = st >= T_BIG;
  bigRock.visible = landed && st < T_BURST + 1.5;
  bigRock.position.copy(CEN).setY(-0.5);
  const burstA = st - T_BURST;
  shell.forEach((s, k) => {
    if (burstA < 0) { s.position.copy(s.userData.p0); s.rotation.set(k, k * 2, 0); s.scale.setScalar(1); }
    else { const a = s.userData.a; s.position.set(s.userData.p0.x + Math.cos(a) * 12 * burstA, s.userData.p0.y + 10 * burstA - 14 * burstA * burstA, s.userData.p0.z + Math.sin(a) * 12 * burstA); s.rotation.set(k + burstA * 6, k * 2 + burstA * 4, 0); s.scale.setScalar(Math.max(0, 1 - burstA / 1.5)); }
  });
  const crackGlow = ss(T_CRACK, T_BURST, st) * (0.5 + 0.5 * Math.sin(st * 14));
  cracks.material.opacity = landed && burstA < 0 ? 0.25 + 0.5 * crackGlow : 0;
  eggLight.intensity = landed ? lerp(150, 400, crackGlow) : 0;
  eggG.visible = st >= T_BURST - 0.05;
  eggG.position.copy(CEN);
  const wob = st < T_HATCH ? ss(T_BURST + 0.4, T_HATCH, st) : 0;
  eggG.rotation.z = Math.sin(st * 18) * 0.12 * wob; eggG.rotation.x = Math.cos(st * 15) * 0.06 * wob;
  eggG.position.y = Math.abs(Math.sin(st * 9)) * 0.6 * wob;
  const ha = st - T_HATCH;
  if (ha < 0) { eggTop.position.set(0, 3.6, 0); eggTop.rotation.set(0, 0, 0); eggTop.visible = true; }
  else { eggTop.position.set(ha * 4, 3.6 + ha * 12 - 14 * ha * ha, -ha * 2); eggTop.rotation.set(ha * 5, 0, ha * 3); eggTop.visible = ha < 1.4; }
  // dragon
  const bobP = vpos(BOBI, Math.min(st, T_SNEEZE2));
  drag.visible = ha > 0;
  if (drag.visible) {
    const pop = backOut(ha / 0.35);
    const toB = bobP.clone().sub(CEN).setY(0).normalize();
    const hop = ss(T_HOP, T_HOP + 0.8, st);
    const dpos = CEN.clone().add(toB.clone().multiplyScalar(lerp(0, CEN.distanceTo(bobP.clone().setY(0)) - 5.2, hop)));
    dpos.y = (ha < 1.4 ? 2.2 : lerp(2.2, 0, ss(T_HOP, T_HOP + 0.3, st))) + Math.abs(Math.sin(st * 9)) * 1.4 * (hop > 0 && hop < 1 ? 1 : 0);
    drag.position.copy(dpos); drag.scale.setScalar(0.95 * pop);
    const look = Math.atan2(toB.x, toB.z);
    const toBar = BARP.clone().sub(dpos).setY(0); drag.rotation.set(0, ha < 0.9 ? look + Math.sin(st * 4) * 0.7 : (st > T_SNEEZE2 + 0.6 ? Math.atan2(toBar.x, toBar.z) : look), 0);
    const head = drag.userData.head;
    const sn = st - T_SNEEZE;
    const sn2 = st - T_SNEEZE2; head.rotation.x = (sn > -0.35 && sn < 0) || (sn2 > -0.35 && sn2 < 0) ? -0.35 : ((sn >= 0 && sn < 0.25) || (sn2 >= 0 && sn2 < 0.25) ? 0.35 : Math.sin(st * 2) * 0.08);
    head.rotation.z = st > T_HOP + 0.8 && st < T_SNEEZE2 ? Math.sin(st * 5) * 0.25 : (st > T_SNEEZE2 + 1 ? 0.35 : 0);
    drag.userData['wing-1'].rotation.z = Math.sin(st * 10) * 0.4; drag.userData['wing1'].rotation.z = -Math.sin(st * 10) * 0.4;
  }
  sneeze.forEach((s, j) => {
    let a = st - T_SNEEZE - j * 0.02; if (st > T_SNEEZE2 - 0.1) a = st - T_SNEEZE2 - j * 0.02; s.visible = a > 0 && a < 0.7;
    if (!s.visible) return;
    const from = drag.position.clone().add(new THREE.Vector3(0, 4.6, 0)); const to = bobP.clone().add(new THREE.Vector3(0, 3.6, 0));
    const p = from.lerp(to, Math.min(1, a / 0.35)); p.x += Math.sin(j * 3) * a * 2; p.y += Math.cos(j * 5) * a * 1.5;
    s.position.copy(p); s.scale.setScalar(0.5 + a * 2); s.material.opacity = Math.max(0, 1 - a / 0.7);
  });
  // villagers
  let si = 0;
  for (let i = 0; i < N; i++) {
    const v = V[i]; const d = VI(i, st);
    const [x, z] = P(d.x, d.y);
    const isHero = i === BOBI || i === TIMI;
    const sts = d.st;
    const moving = d.spd > 3 && sts !== 3;
    const ph = d.walk; const bob = moving ? Math.abs(Math.sin(ph)) * 0.45 : 0;
    const idleAct = i === D.chop ? 'chop' : ((sts === 0 && !moving) || (isHero && st < 10.4)) ? v.act : 'walk';
    v.root.visible = true;
    v.root.rotation.order = 'YXZ';
    v.root.position.set(x, d.z, z);
    v.root.rotation.set(0, Math.PI / 2 - d.head, 0);
    if (sts === 3) v.root.rotation.x = d.roll; // tumbling
    if (isHero && Math.abs(d.roll) > 0.01) { v.root.rotation.x = -d.roll; v.root.position.y = d.z + Math.sin(Math.abs(d.roll)) * 0.9; }
    v.body.position.y = bob - (idleAct === 'sit' ? 0.55 : 0) - (sts === 4 ? 0.6 : 0);
    v.body.rotation.set(0, 0, 0);
    // soot on Bob after the sneeze
    const soot = i === BOBI ? ss(T_SNEEZE + 0.3, T_SNEEZE + 0.45, st) * (1 - ss(29.2, 30, st) * 0) : 0;
    v.skinMat.color.copy(v.skin0).lerp(C('#3a302c'), soot * 0.75);
    v.tunicMat.color.copy(v.tunic0).lerp(C('#3a302c'), soot * 0.5);
    v.skinMat.emissive.setRGB(0, 0, 0);
    const [aL, aR] = v.arms; aL.rotation.set(0, 0, 0); aR.rotation.set(0, 0, 0);
    let scared = sts === 2 || sts === 3 || (sts === 1 && st > 12.8);
    let lookUp = sts === 1;
    let fk = null;
    if (isHero) {
      const B = i === BOBI;
      lookUp = st > 10.6 && st < 14.3;
      scared = (st > 13.2 && st < 18.6 && !(st > 15.15)) || (st > 19 && st < 27.2) || (st > 28.0 && st < 28.8) || (st > T_BIG - 2 && st < T_BIG + 1.2) || (st > T_BURST && st < T_BURST + 0.7) || (st > T_HATCH && st < T_HATCH + 0.6);
      if (!B && st > 27.2 && st < 39) scared = true;
      if (!B && st > 13.6 && st < 14.75) { fk = 'scared'; v.body.rotation.z = Math.sin(st * 40) * 0.04; }
      if (st > 15.15 && st < 18.7) fk = 'swirl';
      if (!B && st > 29.4 && st < 30.4) fk = 'swirl';
      if (st > T_SNEEZE + 0.35 && st < T_SNEEZE + 1.2 && B) fk = 'blink';
      if (B && st > 27.2 && st < T_BIG - 2 && !(st > 28 && st < 28.8)) fk = 'calm';
      if (st > T_HOP + 0.8 && st < T_SNEEZE2) fk = 'happy';
      if (!B && st > T_HATCH + 0.6) fk = 'happy';
      if (st < 10.4) fk = (st + v.seed) % 5 < 2 ? 'happy' : null;
      if (B && st > 8.55 && st < 10.4) fk = 'sad';
      if (!B && st > 8.55 && st < 10.2) { fk = 'happy'; v.body.rotation.z = Math.sin(st * 30) * 0.08; }
      if (!B && st > 32.7 && st < 34.6) { fk = 'happy'; scared = false; }
      if (B && st > T_SNEEZE2 + 0.2) { fk = 'scared'; scared = true; }
      if (!B && st > T_SNEEZE2 + 0.5) { fk = 'happy'; scared = false; v.body.rotation.z = Math.sin(st * 30) * 0.08; }
    }
    if (i === D.chop) { scared = false; lookUp = false; }
    if (sts === 3) fk = 'swirl';
    if (sts === 4) fk = 'swirl';
    if (i === D.chop) fk = (st + v.blink) % 3.7 < 0.13 ? 'blink' : 'calm';
    if (sts === 6 && !isHero && i !== D.chop) fk = st > T_HATCH + 0.5 ? 'happy' : (st > T_BURST ? 'scared' : 'calm');
    if (sts === 4 || (isHero && st > 15.15 && st < 18.7) || (i === TIMI && st > 29.5 && st < 30.4)) {
      for (let j = 0; j < 3 && si < stars.length; j++) {
        const s = stars[si++]; const a = st * 4 + j * 2.09;
        s.visible = true;
        if (isHero) s.position.set(x + Math.cos(a) * 1.6, 1.8 + Math.sin(st * 3 + j) * 0.2, z + Math.sin(a) * 1.6);
        else s.position.set(x + Math.cos(a) * 1.6, d.z + 5.4, z + Math.sin(a) * 1.6);
      }
    }
    if (i === BOBI && st > 7.85 && st < 10.4) { aR.rotation.x = lerp(-0.9, -2.5, ss(7.85, 8.4, st)); aL.rotation.x = lerp(0, -2.2, ss(7.85, 8.4, st)); }
    else if (i === TIMI && st > 8.55 && st < 10.2) { aL.rotation.x = -0.9; aR.rotation.x = -0.9; aL.rotation.z = -0.5; aR.rotation.z = 0.5; }
    else if (i === TIMI && st > 32.7 && st < 34.6) { aR.rotation.x = -1.35; }
    else if (i === TIMI && st > T_SNEEZE2 + 0.5) { aL.rotation.x = -0.9; aR.rotation.x = -0.9; aL.rotation.z = -0.5; aR.rotation.z = 0.5; }
    else if (scared && !(isHero && d.roll > 0.3)) { aL.rotation.z = -2.5 + Math.sin(st * 28 + i) * 0.35; aR.rotation.z = 2.5 + Math.sin(st * 28 + i + 1) * 0.35; }
    else if (sts === 3) { aL.rotation.z = -2.2; aR.rotation.z = 2.2; }
    else if (isHero && st > T_HOP + 0.9 && i === BOBI) { aR.rotation.x = -1.6 + Math.sin(st * 6) * 0.3; }
    else if (isHero && st > T_HATCH + 0.6 && i === TIMI) { aL.rotation.z = -2.6; aR.rotation.z = 2.6 + Math.sin(st * 10) * 0.2; }
    else if (moving) { aL.rotation.x = Math.sin(ph) * 0.7; aR.rotation.x = -Math.sin(ph) * 0.7; }
    else if (lookUp) { aL.rotation.x = -0.4; }
    else if (idleAct === 'chop') { const sw = Math.sin(st * 7 + v.seed); aR.rotation.x = -1.2 - sw * 1.1; }
    else if (idleAct === 'fish') { aR.rotation.x = -0.9 + Math.sin(st * 1.5 + v.seed) * 0.08; }
    else if (idleAct === 'farm') { const sw = Math.sin(st * 4 + v.seed); aR.rotation.x = -0.7 - sw * 0.6; aL.rotation.x = -0.4 - sw * 0.4; v.body.rotation.x = 0.25 + sw * 0.1; }
    else if (idleAct === 'sit') { v.body.rotation.z = Math.sin(st * 2 + v.seed) * 0.06; }
    if (v.tool) v.tool.visible = (sts === 0 && !moving) || (isHero && st < 14.3) || i === D.chop;
    v.feet.forEach((ft, s) => { const lift = moving ? Math.max(0, Math.sin(ph + s * Math.PI)) * 0.5 : 0; ft.position.y = 0.3 + lift; ft.position.z = 0.1 + (moving ? Math.sin(ph + s * Math.PI) * 0.35 : 0); ft.visible = idleAct !== 'sit'; });
    if (!fk) {
      if (scared) fk = 'scared';
      else if (lookUp) fk = 'calm';
      else { const happy = (idleAct === 'sit' && Math.sin(st * 0.9 + v.seed * 2) > 0.4) || ((st + v.seed * 3) % 9 < 1.2 && !moving); fk = happy && st < 10.4 ? 'happy' : ((st + v.blink) % 3.7 < 0.13 ? 'blink' : 'calm'); }
    }
    if (v.faceMat.map !== FACES[fk]) { v.faceMat.map = FACES[fk]; v.faceMat.needsUpdate = true; }
    v.head.rotation.x = lookUp ? -0.75 : -0.32; v.head.rotation.z = 0;
    let bk = null, ba = 0;
    if (isHero && i === BOBI && st > 14.3 && st < 15.0) { bk = '!'; ba = st - 14.3; }
    else if (isHero && st > T_BURST && st < T_BURST + 1.2) { bk = '!'; ba = st - T_BURST; }
    else if (sts === 1 && !isHero && st < 12.6 && i !== D.mike) { bk = '?'; ba = st - 10.8; }
    else if (i === D.mike && st > 21.8 && st < 23.2) { bk = '?'; ba = st - 21.8; }
    else if (isHero && st > 10.8 && st < 12.4) { bk = '?'; ba = st - 10.8; }
    else if (i === BOBI && ((st > 28.0 && st < 28.9) || (st > 33.2 && st < 33.9))) { bk = '!'; ba = st > 33 ? st - 33.2 : st - 28.0; }
    else if (!isHero && sts === 0 && !moving && st < 10.3 && ((st + v.seed * 5) % 11) < 1.3) { bk = 'heart'; ba = (st + v.seed * 5) % 11; }
    if (bk) { v.bub.visible = true; if (v.bub.material.map !== BUB[bk]) { v.bub.material.map = BUB[bk]; v.bub.material.needsUpdate = true; }
      const s = 2.6 * backOut(ba / 0.25); v.bub.scale.set(s, s, 1); v.bub.position.set(0.8, 7.1 + (bk === 'heart' ? ba * 0.8 : 0), 0); }
    else v.bub.visible = false;
    v.aura.material.opacity = 0;
  }
  for (let j = si; j < stars.length; j++) stars[j].visible = false;
  // hearts at the end
  hearts.forEach((h, j) => {
    const a = st - (T_HOP + 0.9) - j * 0.16; h.visible = a > 0 && a < 1.6;
    if (!h.visible) return;
    const mid = bobP.clone().lerp(drag.position, 0.5);
    h.position.set(mid.x + Math.sin(j * 2.3) * 3, 6 + a * 4, mid.z + Math.cos(j * 1.7) * 3);
    const s = 1.8 * backOut(a / 0.25); h.scale.set(s, s, 1); h.material.opacity = Math.max(0, 1 - Math.max(0, a - 1) / 0.6);
  });
}


const _tmp = new THREE.Vector3();
function hideOccluders(t) {
  const dirty = new Set();
  TREEINST.forEach(T => { if (T.hidden) { T.parts.forEach(([m, i, mx]) => { m.setMatrixAt(i, mx); dirty.add(m); }); T.hidden = false; } });
  const flush = () => dirty.forEach(m => m.instanceMatrix.needsUpdate = true);
  houses.forEach(h => h.outer.visible = true);
  if (t < 5.6 || (t >= 19.6 && t < 22.4) || (t >= 40.4 && t < 43.6)) { flush(); return; }
  const cp = camera.position.clone(); const dir = new THREE.Vector3(); camera.getWorldDirection(dir);
  const segDist = (p, maxL) => { const v = p.clone().sub(cp); const along = v.dot(dir); if (along < 0 || along > maxL) return 1e9; return v.sub(dir.clone().multiplyScalar(along)).length(); };
  const focus = 0.82 * cp.distanceTo(FOCUS);
  houses.forEach((h, k) => { if (k === D.hl && t >= 22.4 && t < 25.6) return; if (k === D.hm && t >= 31.6 && t < 35.4) return; if (segDist(h.outer.position.clone().setY(4), focus) < 9) h.outer.visible = false; });
  V.forEach((v, i) => { if (i === BOBI || i === TIMI || i === MIKEI || i === CHOPI) return; if (t > 52 && Math.hypot(v.root.position.x - BARP.x, v.root.position.z - BARP.z) < 5) { v.root.visible = false; return; } if (segDist(v.root.position.clone().setY(3), focus) < 4.5 || v.root.position.distanceTo(cp) < (t > 56 ? 21 : 9)) v.root.visible = false; });
  const fullD = cp.distanceTo(FOCUS) + 2;
  TREEINST.forEach(T => { if (segDist(new THREE.Vector3(T.x, 7, T.z), fullD) < 9 || segDist(new THREE.Vector3(T.x, 3, T.z), fullD) < 6) { T.parts.forEach(([m, i]) => { m.setMatrixAt(i, ZERO_M); dirty.add(m); }); T.hidden = true; } });
  flush();
}
window.renderFrame = (f) => {
  const t = f / FPS;
  const st = simTime(t);
  if (t >= COLD && t < CARD) { drawOverlay(t); return out.toDataURL('image/jpeg', 0.92); }
  update(st, t);
  gags(st);
  dunkPose(st);
  shot(t, st);
  hideOccluders(t);
  if (shakeAmt > 0.02) { camera.position.x += Math.sin(t * 71) * shakeAmt; camera.position.y += Math.sin(t * 53) * shakeAmt; }
  renderer.render(scene, camera);
  octx.drawImage(renderer.domElement, 0, 0);
  drawOverlay(t);
  return out.toDataURL('image/jpeg', 0.92);
};
window.READY = true;
