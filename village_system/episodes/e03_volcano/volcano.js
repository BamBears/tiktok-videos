import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const SW = 1080, SH = 1920, FPS = 30;
const D = await (await fetch('volcano.json')).json();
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
// ================= VOLCANO EPISODE =================
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const C = h => new THREE.Color(h);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const U = V3(D.U[0], 0, D.U[1]), A = V3(D.A[0], 0, D.A[1]);   // U = screen right (s), A = camera side (l)
const SL = (s, l, h = 0) => V3(U.x * s + A.x * l, h, U.z * s + A.z * l);
const YAW = Math.atan2(A.x, A.z);                             // local x -> U, local z -> A
const lerpA = (a, b, k) => { const d = ((b - a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; return a + d * k; };
const FW = h => { const c = Math.cos(h), s = Math.sin(h); return Math.atan2(U.z * c + A.z * s, U.x * c + A.x * s); }; // heading in (s,l) space -> world
const TOTAL = 88.2, NF = Math.round(TOTAL * FPS);
const COLD = 3.65, CARD = 4.45;
const T_ERUPT = 14.6, T_EYES = 19.6, T_BURP = 27.85, T_LAVA = 31.4, T_FEED = 55.9, T_SPIT = 60.95, T_CORN = 64.3, T_GULP = 65.5, T_POP = 70.0, T_HOME = 79.0, T_KPOP = 83.0, T_NOM = 85.3;
const simTime = t => t < 1.9 ? 47.05 + t * 0.32 : t < COLD ? 49.05 + (t - 1.9) * 0.4 : t < CARD ? 0 : t;
const BOBI = 0, TIMI = 1, MIKEI = 3, STEVEI = 4, FISH = 5;
const SPECIAL = [BOBI, TIMI, MIKEI, STEVEI, FISH];
const HSL = houses.map(h => [h.base.x * U.x + h.base.z * U.z, h.base.x * A.x + h.base.z * A.z]);
const HL = houses[D.mikeH], INNER = D.inner, RIDGE = 10.35;
const G = new THREE.Group(); G.rotation.y = YAW; scene.add(G);   // everything in G uses (s, y, l) coordinates
const hrg = mulberry(5); const HR = Array.from({ length: 4001 }, () => hrg());
const mesh = (geo, mat, p, par = G, sh = true) => { const m = new THREE.Mesh(geo, mat); if (p) m.position.set(...p); m.castShadow = sh; par.add(m); return m; };
// ballistic arc a->b in time T with gravity g
const arc = (a, b, T, g, x) => { const k = clamp(x, 0, T); const vy = (b[1] - a[1] + 0.5 * g * T * T) / T; return [lerp(a[0], b[0], k / T), a[1] + vy * k - 0.5 * g * k * k, lerp(a[2], b[2], k / T)]; };

// ---------- looks ----------
V[BOBI].tunic0 = C('#ffcc1a'); V[TIMI].tunic0 = C('#3a8dde'); V[MIKEI].tunic0 = C('#ff6fa0'); V[STEVEI].tunic0 = C('#39b56a'); V[FISH].tunic0 = C('#d8342c');
const beard = new THREE.Group(); V[BOBI].head.add(beard);
{ const m = toon('#7a4a22'); for (const [x, y, z, s] of [[0, -1.15, 0.95, 0.62], [-0.55, -0.95, 0.9, 0.5], [0.55, -0.95, 0.9, 0.5], [-0.95, -0.55, 0.7, 0.4], [0.95, -0.55, 0.7, 0.4], [0, -1.75, 0.95, 0.5], [0, -2.2, 1.0, 0.33]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(s, 12, 9), m); b.position.set(x, y, z); beard.add(b); } }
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

// ---------- lava material ----------
const uT = { value: 0 }, uCool = { value: 0 };
const lavaMat = (scale, speed, extra = {}) => new THREE.ShaderMaterial(Object.assign({
  uniforms: { uT, uCool, uS: { value: scale }, uV: { value: speed }, uCut: { value: 9 }, cA: { value: C('#b3240c') }, cB: { value: C('#ff5410') }, cC: { value: C('#ffbe28') }, cD: { value: C('#fff0a0') }, cK: { value: C('#4a3230') } },
  vertexShader: `#include <common>
  #include <logdepthbuf_pars_vertex>
  attribute vec3 fl; varying vec3 vF; void main(){ vF = fl; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); 
  #include <logdepthbuf_vertex>
  }`,
  fragmentShader: `#include <common>
  #include <logdepthbuf_pars_fragment>
  varying vec3 vF; uniform float uT,uS,uV,uCut,uCool; uniform vec3 cA,cB,cC,cD,cK;
  float h(vec2 p){ p=fract(p*vec2(123.34,345.45)); p+=dot(p,p+34.345); return fract(p.x*p.y);} 
  float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} 
  void main(){
  #include <logdepthbuf_fragment>
  if (vF.y > uCut) discard;
  vec2 p = vec2(vF.x, vF.y*1.0)*uS; p.y -= uT*uV; vec2 w = vec2(n(p*1.3+uT*.25), n(p*1.3+7.-uT*.2)); float a = n(p+w*1.7); a = a*.7 + n(p*2.3+w)*.3;
  vec3 c = mix(cA, cB, smoothstep(.27,.34,a)); c = mix(c, cC, smoothstep(.53,.58,a)); c = mix(c, cD, smoothstep(.70,.74,a));
  float e = max(vF.z, smoothstep(uCut-1.6, uCut, vF.y)); c = mix(c, cC, smoothstep(.45,.8,e)); c = mix(c, cD, smoothstep(.82,.95,e));
  c = mix(c, mix(cK, cA, smoothstep(.6,.7,a)), uCool); gl_FragColor = vec4(c,1.0);
  #include <colorspace_fragment>
  }` }, extra));

// ---------- the volcano ----------
const VH = 26, VR0 = 21.5, VR1 = 5.4;
const vr = u => VR1 + (VR0 - VR1) * Math.pow(Math.max(0, 1 - u), 1.75);
const STREAMS = [[0.12, 2.6], [Math.PI - 0.1, 2.6], [0.66, 1.5], [2.5, 1.5], [-Math.PI / 2, 2.4]];
const angD = (a, b) => Math.abs(((a - b + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI);
const vol = new THREE.Group(); G.add(vol);
const vpos = (a, u, off = 0) => { const r = vr(u), dr = (vr(u + 0.01) - r) / 0.01, L = Math.hypot(VH, dr); return [Math.cos(a) * (r + off * VH / L), u * VH - off * dr / L, Math.sin(a) * (r + off * VH / L)]; };
{
  const NA = 44, NU = 13; const P0 = [], col = []; const cols = [C('#6f5240'), C('#7d5c46'), C('#5c4337'), C('#8b674d'), C('#4c3a35')]; const rr_ = mulberry(31); const dis = [];
  for (let j = 0; j <= NU; j++) { dis.push([]); for (let i = 0; i < NA; i++) { const a = i / NA * Math.PI * 2, u = j / NU; let m = 1; if (angD(a, Math.PI / 2) < 0.8 && u > 0.12 && u < 0.9) m = 0; for (const s of STREAMS) if (angD(a, s[0]) * vr(u) < s[1] + 2.4) m = 0; dis[j].push((rr_() - 0.35) * 1.5 * m * (j && j < NU ? 1 : 0.3)); } }
  const pt = (i, j) => { const a = i / NA * Math.PI * 2; return vpos(a, j / NU, dis[j][i % NA]); };
  const quad = (a, b, c, d, k) => { for (const p of [a, c, b, b, c, d]) P0.push(...p); for (let q = 0; q < 6; q++) col.push(k.r, k.g, k.b); };
  for (let j = 0; j < NU; j++) for (let i = 0; i < NA; i++) { const band = j >= NU - 2 ? 4 : Math.sin(j * 1.9 + Math.sin(i * 0.57) * 0.9) > 0.35 ? 3 : Math.floor(rr_() * 3); quad(pt(i, j), pt(i + 1, j), pt(i, j + 1), pt(i + 1, j + 1), cols[band]); }
  for (let i = 0; i < NA; i++) { const a = i / NA * 6.28319, b = (i + 1) / NA * 6.28319; const I = (x, r, y) => [Math.cos(x) * r, y, Math.sin(x) * r]; const t0 = pt(i, NU), t1 = pt(i + 1, NU); quad(t0, t1, I(a, 4.6, VH + 0.25), I(b, 4.6, VH + 0.25), cols[4]); quad(I(a, 4.6, VH + 0.25), I(b, 4.6, VH + 0.25), I(a, 4.0, VH - 4), I(b, 4.0, VH - 4), cols[2]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P0, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: grad, side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; vol.add(m);
  // rocks around the foot
  const rk = new THREE.DodecahedronGeometry(1, 0); for (let i = 0; i < 46; i++) { const a = i / 46 * 6.283 + rr_() * 0.1; if (STREAMS.some(s => angD(a, s[0]) < 0.16)) continue; const r = VR0 - 0.4 + rr_() * 1.6; const q = new THREE.Mesh(rk, toon(['#6f5240', '#5c4337', '#8b674d'][i % 3])); q.position.set(Math.cos(a) * r, 0.4, Math.sin(a) * r); q.scale.setScalar(0.9 + rr_() * 1.3); q.rotation.set(i, i * 2, 0); q.castShadow = true; vol.add(q); }
}
function gridGeo(nx, ny, fn) { const p = [], f = [], ix = []; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const [a, b] = fn(i / nx, j / ny); p.push(...a); f.push(...b); } for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const q = j * (nx + 1) + i; ix.push(q, q + nx + 1, q + 1, q + 1, q + nx + 1, q + nx + 2); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('fl', new THREE.Float32BufferAttribute(f, 3)); g.setIndex(ix); return g; }
const streams = STREAMS.map(([a, w], k) => { const g = gridGeo(8, 34, (i, j) => { const u = 1 - j * 1.02; const ww = w * (0.75 + 0.75 * j) * (1 + 0.16 * Math.sin(j * 17 + k * 2)); const x = (i - 0.5) * 2; const uu = clamp(u, 0, 1); const r = vr(uu); const a2 = a + x * ww / r + 0.07 * Math.sin(j * 7 + k) * j; const p = vpos(a2, uu, 0.22 + 0.75 * Math.sqrt(Math.max(0, 1 - x * x))); return [p, [x * ww, j * 34, Math.abs(x) ** 3]]; }); const m = new THREE.Mesh(g, lavaMat(0.33, 2.6, { side: THREE.DoubleSide })); m.frustumCulled = false; vol.add(m); return m; });
const craterL = new THREE.Mesh(gridGeo(30, 5, (i, j) => { const a = i * 6.28319; return [[Math.cos(a) * j * 4.5, 0, Math.sin(a) * j * 4.5], [Math.cos(a) * j * 4.5, Math.sin(a) * j * 4.5, j ** 4]]; }), lavaMat(0.35, 0.5, { side: THREE.DoubleSide })); vol.add(craterL);
// cute face on the camera side
function vface(draw) { const c = document.createElement('canvas'); c.width = 640; c.height = 480; const x = c.getContext('2d'); x.lineCap = x.lineJoin = 'round'; x.strokeStyle = x.fillStyle = '#20141a'; x.lineWidth = 12; draw(x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const eye = (x, cx, cy, r, px = 0, py = 0, pr = 0.5) => { x.fillStyle = '#fff'; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#20141a'; x.beginPath(); x.arc(cx + px * r, cy + py * r, r * pr, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(cx + px * r + r * 0.17, cy + py * r - r * 0.19, r * 0.15, 0, 7); x.fill(); x.fillStyle = '#20141a'; };
const blush = (x, r = 40, col = 'rgba(255,90,90,0.75)') => { x.fillStyle = col; for (const c of [92, 548]) { x.beginPath(); x.ellipse(c, 300, r * 1.15, r * 0.75, 0, 0, 7); x.fill(); } x.fillStyle = '#20141a'; };
const arcE = (x, up) => { x.lineWidth = 17; for (const c of [190, 450]) { x.beginPath(); up ? x.arc(c, 215, 46, Math.PI * 1.1, Math.PI * 1.9) : x.arc(c, 170, 46, Math.PI * 0.1, Math.PI * 0.9); x.stroke(); } x.lineWidth = 12; };
const mouth = (x, w, h, y = 340) => { x.fillStyle = '#6a1420'; x.beginPath(); x.ellipse(320, y, w, h, 0, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#ff7a2a'; x.beginPath(); x.ellipse(320, y + h * 0.5, w * 0.62, h * 0.36, 0, 0, 7); x.fill(); x.fillStyle = '#20141a'; };
const VF = {
  sleep: vface(x => { arcE(x, false); blush(x); x.beginPath(); x.arc(320, 320, 16, 0, 7); x.stroke(); }),
  awake: vface(x => { eye(x, 190, 190, 74); eye(x, 450, 190, 74); blush(x); x.lineWidth = 15; x.beginPath(); x.arc(320, 300, 40, 0.15 * Math.PI, 0.85 * Math.PI); x.stroke(); }),
  up: vface(x => { eye(x, 190, 190, 74, 0.1, -0.42); eye(x, 450, 190, 74, -0.1, -0.42); blush(x); x.lineWidth = 15; x.beginPath(); x.moveTo(285, 335); x.lineTo(355, 335); x.stroke(); }),
  puff: vface(x => { eye(x, 190, 185, 78, 0, 0, 0.26); eye(x, 450, 185, 78, 0, 0, 0.26); blush(x, 78, 'rgba(255,60,60,0.9)'); x.lineWidth = 15; x.beginPath(); x.moveTo(270, 340); x.quadraticCurveTo(295, 318, 320, 340); x.quadraticCurveTo(345, 362, 370, 340); x.stroke(); }),
  burp: vface(x => { x.lineWidth = 18; for (const s of [-1, 1]) { const c = 320 + s * 135; x.beginPath(); x.moveTo(c + s * 50, 130); x.lineTo(c - s * 38, 180); x.lineTo(c + s * 50, 226); x.stroke(); } x.lineWidth = 13; blush(x); mouth(x, 84, 92, 355); }),
  smug: vface(x => { for (const c of [190, 450]) { eye(x, c, 195, 70, 0, 0.12); x.fillStyle = '#6f5240'; x.beginPath(); x.arc(c, 195, 72, Math.PI, 0); x.fill(); x.lineWidth = 15; x.beginPath(); x.moveTo(c - 78, 195); x.lineTo(c + 78, 195); x.stroke(); } blush(x); x.beginPath(); x.arc(335, 290, 60, 0.12 * Math.PI, 0.75 * Math.PI); x.stroke(); }),
  happy: vface(x => { arcE(x, true); blush(x); x.lineWidth = 13; x.fillStyle = '#6a1420'; x.beginPath(); x.arc(320, 290, 72, 0, Math.PI); x.closePath(); x.fill(); x.stroke(); x.fillStyle = '#ff7a2a'; x.beginPath(); x.ellipse(320, 335, 38, 18, 0, 0, 7); x.fill(); }),
  hungry: vface(x => { eye(x, 190, 180, 76, 0.1, -0.3, 0.62); eye(x, 450, 180, 76, -0.1, -0.3, 0.62); blush(x); mouth(x, 78, 62, 345); x.fillStyle = '#8fd8ff'; x.beginPath(); x.ellipse(398, 392, 11, 26, 0, 0, 7); x.fill(); x.lineWidth = 5; x.stroke(); }),
  chew0: vface(x => { arcE(x, true); blush(x, 70); mouth(x, 40, 12, 335); }),
  chew1: vface(x => { arcE(x, true); blush(x, 46); mouth(x, 56, 44, 340); }),
  yuck: vface(x => { eye(x, 190, 190, 72, 0, 0.3, 0.35); eye(x, 450, 190, 72, 0, 0.3, 0.35); x.lineWidth = 15; x.beginPath(); x.moveTo(250, 345); for (let i = 1; i <= 6; i++) x.lineTo(250 + i * 23, 345 + (i % 2 ? -18 : 18)); x.stroke(); x.fillStyle = '#ff7a94'; x.beginPath(); x.ellipse(350, 380, 24, 36, 0, 0, 7); x.fill(); x.stroke(); }),
  sick: vface(x => { x.save(); x.translate(320, 250); x.scale(1.35, 1); const gr = x.createRadialGradient(0, 0, 20, 0, 0, 225); gr.addColorStop(0, 'rgba(120,200,50,0.75)'); gr.addColorStop(0.6, 'rgba(120,200,50,0.5)'); gr.addColorStop(1, 'rgba(120,200,50,0)'); x.fillStyle = gr; x.fillRect(-237, -250, 474, 480); x.restore(); x.fillStyle = '#20141a'; x.lineWidth = 11; for (const c of [190, 450]) { x.fillStyle = '#fff'; x.beginPath(); x.arc(c, 185, 74, 0, 7); x.fill(); x.stroke(); x.beginPath(); for (let j = 0; j < 44; j++) { const a = j * 0.42, r = j * 1.35; x.lineTo(c + Math.cos(a) * r, 185 + Math.sin(a) * r); } x.stroke(); } blush(x, 84, 'rgba(90,170,50,0.95)'); x.lineWidth = 15; x.beginPath(); x.moveTo(250, 345); for (let i = 1; i <= 6; i++) x.lineTo(250 + i * 23, 345 + (i % 2 ? -16 : 16)); x.stroke(); }),
};
const vfaceMat = new THREE.MeshBasicMaterial({ map: VF.sleep, transparent: true, depthWrite: false, side: THREE.DoubleSide });
{ const g = gridGeo(24, 16, (i, j) => [vpos(Math.PI / 2 + (0.5 - i) * 1.3 * (1 + 0.25 * j), 0.2 + j * 0.62, 0.42), [0, 0, 0]]); const uv = []; for (let j = 0; j <= 16; j++) for (let i = 0; i <= 24; i++) uv.push(i / 24, j / 16); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); const m = new THREE.Mesh(g, vfaceMat); m.renderOrder = 2; vol.add(m); vfaceMat.userData.m = m; }
function volFace(t) {
  if (t < 18.9) return null; if (t < T_EYES) return 'sleep'; if (t < 21) return (t > 20.3 && t < 20.42) ? 'sleep' : 'awake'; if (t < 26.2) return 'up'; if (t < T_BURP) return 'puff'; if (t < 29.0) return 'burp'; if (t < T_LAVA) return 'smug';
  if (t < T_FEED) return 'happy'; if (t < 59.05) return 'hungry'; if (t < 60.55) return (t * 5) % 1 < 0.5 ? 'chew0' : 'chew1'; if (t < T_SPIT) return 'puff'; if (t < 61.4) return 'burp'; if (t < 62.75) return 'yuck'; if (t < T_GULP) return 'hungry'; if (t < 66.5) return (t * 5) % 1 < 0.5 ? 'chew0' : 'chew1';
  if (t < 68.4) return 'awake'; if (t < T_POP) return 'sick'; if (t < 73.2) return 'burp'; return 'happy';
}
// ---------- lava pool ----------
const NT = 170, NRG = 9, RF = [0.2, 0.5, 0.75, 0.88, 0.94, 0.97, 0.985, 0.995, 1.0, 1.0];
const outl = th => { const a = angD(th, Math.PI / 2); return 1 + 0.09 * Math.sin(3 * th + 1) + 0.05 * Math.sin(7 * th + 2) + 0.03 * Math.sin(13 * th) - 0.13 * Math.exp(-((a / 0.55) ** 2)); };
const poolR = t => t < T_LAVA + 1.0 ? 0 : t < 35.2 ? lerp(18, 46, clamp((t - T_LAVA - 1) / 2.8, 0, 1)) : lerp(46, 63, ss(34.6, 37.5, t));
const LAVA_Y = 1.45;
const pool = new THREE.Mesh(gridGeo(NT, NRG, (i, j) => { const a = -Math.PI / 2 + i * 6.28319; return [[0, 0, 0], [(i - 0.5) * 6.28319 * 8, 0, j > 0.6 ? (j - 0.6) / 0.4 : 0]]; }), lavaMat(0.6, 0.9, { side: THREE.DoubleSide })); pool.frustumCulled = false; pool.material.uniforms.uCut.value = 99; G.add(pool);
function setPool(t) { const R0 = poolR(t); pool.visible = R0 > 0; if (!pool.visible) return; const p = pool.geometry.attributes.position, f = pool.geometry.attributes.fl; for (let j = 0; j <= NRG; j++) for (let i = 0; i <= NT; i++) { const a = -Math.PI / 2 + i / NT * 6.28319, r = R0 * outl(a) * RF[j] * (1 + 0.006 * Math.sin(a * 20 + t * 4)); const y = j >= NRG ? -0.2 : LAVA_Y * Math.sqrt(Math.max(0, 1 - Math.max(0, (RF[j] - 0.955) / 0.0455) ** 2)) + (j < 6 ? 0.12 * Math.sin(a * 9 + r * 0.4 - t * 3) : 0); const q = j * (NT + 1) + i; p.setXYZ(q, Math.cos(a) * r, y, Math.sin(a) * r); f.setY(q, r * 0.2); f.setZ(q, clamp((r - R0 * outl(a) * 0.95) / (R0 * 0.05) + 0.1, 0, 1)); } p.needsUpdate = f.needsUpdate = true; }
const lavaR = (t, a) => poolR(t) * outl(a);
// surf wave behind Tim
const wave = new THREE.Mesh(gridGeo(30, 12, (i, j) => { const x = (i - 0.5) * 2, w = Math.cos(x * 1.45); const a = j * 2.35; const R0 = 4.2 * (0.25 + 0.75 * w); return [[-6.2 + Math.abs(x) ** 2 * 1.5 + (1 - Math.cos(a)) * R0 * 0.55 - (1 - j) * 3, Math.sin(Math.min(a, 1.9)) * R0 * 1.5 - (a > 1.9 ? (a - 1.9) * R0 * 0.7 : 0) - 0.3, x * 8.5], [x * 8, -j * 8, Math.max(0, (j - 0.72) / 0.28)]]; }), lavaMat(0.4, 2.6, { side: THREE.DoubleSide })); wave.frustumCulled = false; G.add(wave);

// ---------- props ----------
const wood = toon('#a8703c'), woodD = toon('#7a4b2a');
const camp = new THREE.Group(); G.add(camp);
const stick = mesh(new THREE.CylinderGeometry(0.11, 0.15, 1, 7), woodD, null, camp);
const kernel = new THREE.Group(); camp.add(kernel);
{ const k = new THREE.Mesh(new THREE.SphereGeometry(0.42, 14, 10), toon('#ffc21f')); k.scale.set(1, 1.2, 0.85); kernel.add(k); const b = new THREE.Mesh(new THREE.ConeGeometry(0.27, 0.45, 10), toon('#fff0c0')); b.position.y = -0.55; b.rotation.x = Math.PI; kernel.add(b); }
const popGeo = (() => { const gs = []; const cs = [C('#e8a93a'), C('#fff6df'), C('#fffdf4'), C('#fdeecb'), C('#fffaf0'), C('#fff3d6')]; [[0, -0.1, 0, 0.5], [0.48, 0.18, 0.12, 0.6], [-0.42, 0.22, 0.28, 0.6], [-0.05, 0.3, -0.5, 0.56], [0.02, 0.58, 0.05, 0.56], [0.1, -0.05, 0.55, 0.46]].forEach((b, i) => { const g = new THREE.IcosahedronGeometry(b[3], 1); g.translate(b[0], b[1], b[2]); const n = g.attributes.position.count, c = new Float32Array(n * 3); for (let j = 0; j < n; j++) c.set([cs[i].r, cs[i].g, cs[i].b], j * 3); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); gs.push(g); }); return mergeGeometries(gs); })();
const popMat = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: grad, emissive: '#3a3020' });
const popOne = new THREE.Mesh(popGeo, popMat); popOne.castShadow = true; camp.add(popOne);
// cracks before the eruption
const cracks = []; { const cm = new THREE.MeshBasicMaterial({ color: '#ff7a1a', polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 }), cm2 = new THREE.MeshBasicMaterial({ color: '#3a1a10', polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5 }); for (let k = 0; k < 9; k++) { const a = k / 9 * 6.283 + 0.35; for (const [w, m, y] of [[1.0, cm2, 0.07], [0.45, cm, 0.1]]) { const pts = []; for (let i = 0; i <= 8; i++) { const r = 2.6 + i * 1.7, z = ((i % 2) * 2 - 1) * 0.55 * (i ? 1 : 0), ww = w * (1 - i / 8.5); pts.push([r, z - ww, r, z + ww]); } const p = [], ix = []; pts.forEach(q => p.push(Math.cos(a) * q[0] - Math.sin(a) * q[1], 0, Math.sin(a) * q[0] + Math.cos(a) * q[1], Math.cos(a) * q[2] - Math.sin(a) * q[3], 0, Math.sin(a) * q[2] + Math.cos(a) * q[3])); for (let i = 0; i < 8; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); const q = new THREE.Mesh(g, m); m.side = THREE.DoubleSide; q.position.y = y; G.add(q); cracks.push(q); } } }
// Mike's deck
const deck = new THREE.Group(); G.add(deck); { const d = mesh(new THREE.CylinderGeometry(8.2, 8.2, 0.5, 18), wood, [0, 0, 0], deck); d.receiveShadow = true; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283 + 0.39; const p = mesh(new THREE.CylinderGeometry(0.3, 0.3, 4.4, 7), woodD, [Math.cos(a) * 7.4, -2.2, Math.sin(a) * 7.4], deck); } }
// catapult
const cat = new THREE.Group(); G.add(cat); cat.position.set(-13, 0, 64); cat.rotation.y = Math.atan2(13, -64) ; // local +z toward the crater
const catArm = new THREE.Group(); cat.add(catArm); catArm.position.set(0, 4.6, 0);
{ for (const s of [-1, 1]) { mesh(new THREE.BoxGeometry(0.7, 0.7, 10), wood, [s * 2.4, 1.3, 0], cat); const a = mesh(new THREE.BoxGeometry(0.6, 5, 0.6), woodD, [s * 2.4, 3, -1], cat); a.rotation.x = 0.35; const b = mesh(new THREE.BoxGeometry(0.6, 5, 0.6), woodD, [s * 2.4, 3, 1], cat); b.rotation.x = -0.35; for (const z of [-3.6, 3.6]) { const w = mesh(new THREE.CylinderGeometry(1.4, 1.4, 0.6, 14), woodD, [s * 3.2, 1.4, z], cat); w.rotation.z = Math.PI / 2; const h = mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.8, 8), toon('#ffd84a'), [s * 3.25, 1.4, z], cat); h.rotation.z = Math.PI / 2; } }
  const ax = mesh(new THREE.CylinderGeometry(0.35, 0.35, 5.6, 8), woodD, [0, 4.6, 0], cat); ax.rotation.z = Math.PI / 2; mesh(new THREE.BoxGeometry(4.6, 0.6, 0.6), wood, [0, 1.3, 4.2], cat); mesh(new THREE.BoxGeometry(4.6, 0.6, 0.6), wood, [0, 1.3, -4.2], cat);
  mesh(new THREE.BoxGeometry(0.7, 0.6, 11), wood, [0, 0, -3.2], catArm); const bk = mesh(new THREE.SphereGeometry(2.0, 18, 10, 0, 7, Math.PI / 2, Math.PI / 2), toon('#8a5426', { side: THREE.DoubleSide }), [0, 1.6, -8.6], catArm); bk.scale.y = 0.8; mesh(new THREE.BoxGeometry(2.4, 2.2, 1.8), toon('#8f8c98'), [0, -1, 2.6], catArm); }
const LAUNCH = [[58.2, 'chair'], [58.85, 'turnip'], [59.5, 'steve'], [T_CORN, 'corn']], FLY = 0.95;
const catAng = t => { for (const [t0] of LAUNCH) { const a = t - t0; if (a >= -0.12 && a < 0) return lerp(-0.42, 1.15, ((a + 0.12) / 0.12) ** 2); if (a >= 0 && a < 0.42) return lerp(1.15, -0.42, ss(0.2, 0.42, a)) + Math.sin(a * 40) * 0.08 * Math.exp(-a * 8); } return -0.42; };
const bucketAt = t => { const a = catAng(t), y = 1.9, z = -8.6; const c = Math.cos(a), s = Math.sin(a); const ly = 4.6 + y * c - z * s, lz = y * s + z * c; const r = cat.rotation.y; return [-13 + Math.sin(r) * lz, ly, 64 + Math.cos(r) * lz]; };
const REL = bucketAt(LAUNCH[0][0] - 0.0001);
const itemAt = (k, t) => { const a = t - LAUNCH[k][0]; return a < 0 ? bucketAt(t) : arc(REL, [0, VH - 1, 0], FLY, 95, a); };
const chair = new THREE.Group(); G.add(chair); { const m = toon('#d9467a'); mesh(new THREE.BoxGeometry(2.2, 0.35, 2.2), m, [0, 0.6, 0], chair); mesh(new THREE.BoxGeometry(2.2, 2.6, 0.35), m, [0, 1.9, -0.95], chair); for (const x of [-0.9, 0.9]) for (const z of [-0.9, 0.9]) mesh(new THREE.BoxGeometry(0.3, 1.6, 0.3), woodD, [x, -0.3, z], chair); }
const turnip = new THREE.Group(); G.add(turnip); { const b = mesh(new THREE.SphereGeometry(1, 14, 10), toon('#f6e6f2'), [0, 0, 0], turnip); mesh(new THREE.SphereGeometry(1.03, 14, 8, 0, 7, 0, 1.2), toon('#b455b0'), [0, 0, 0], turnip); for (let i = 0; i < 3; i++) { const l = mesh(new THREE.ConeGeometry(0.22, 1.3, 5), toon('#5cc04a'), [Math.sin(i * 2.1) * 0.3, 1.45, Math.cos(i * 2.1) * 0.3], turnip); l.rotation.set(Math.cos(i * 2.1) * 0.4, 0, -Math.sin(i * 2.1) * 0.4); } turnip.scale.setScalar(1.3); }
function cob(sc) { const g = new THREE.Group(); const c = mesh(new THREE.CapsuleGeometry(0.55, 1.7, 5, 12), toon('#ffcf2e'), [0, 0, 0], g); for (let r = 0; r < 5; r++) for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283 + (r % 2) * 0.39; const k = new THREE.Mesh(new THREE.SphereGeometry(0.17, 6, 5), toon('#f2ac12')); k.position.set(Math.cos(a) * 0.5, -0.85 + r * 0.45, Math.sin(a) * 0.5); g.add(k); } for (let i = 0; i < 3; i++) { const l = mesh(new THREE.ConeGeometry(0.5, 1.9, 6), toon('#5cc04a'), [Math.cos(i * 2.1) * 0.35, -1.1, Math.sin(i * 2.1) * 0.35], g); l.rotation.set(Math.sin(i * 2.1) * 0.35, 0, -Math.cos(i * 2.1) * 0.35); } g.scale.setScalar(sc); return g; }
const sack = new THREE.Group(); G.add(sack); { const s = mesh(new THREE.SphereGeometry(2.6, 18, 14), toon('#c9a26a'), [0, 1.8, 0], sack); s.scale.set(1.05, 1, 1.05); mesh(new THREE.TorusGeometry(1.9, 0.35, 8, 20), toon('#a8814c'), [0, 3.7, 0], sack).rotation.x = Math.PI / 2; for (let i = 0; i < 9; i++) { const c = cob(0.95); const a = i * 2.4, r = i ? 0.55 + (i % 3) * 0.45 : 0; c.position.set(Math.cos(a) * r, 4.5 + (i % 2) * 0.35, Math.sin(a) * r); c.rotation.set(Math.sin(a) * 0.5, i, -Math.cos(a) * 0.5); sack.add(c); } }
const cobs = []; for (let i = 0; i < 14; i++) { const c = cob(0.8); G.add(c); cobs.push(c); }
// surfing door
const door = new THREE.Group(); G.add(door); { mesh(new THREE.BoxGeometry(5.6, 0.45, 3.0), toon('#8a5230'), [0, 0, 0], door); for (const z of [-0.95, 0, 0.95]) mesh(new THREE.BoxGeometry(5.65, 0.1, 0.1), woodD, [0, 0.24, z], door, false); mesh(new THREE.SphereGeometry(0.3, 10, 8), toon('#ffd84a'), [1.6, 0.4, 0.8], door); }
// fishing rod, line, boot
const rod = mesh(new THREE.CylinderGeometry(0.07, 0.16, 1, 7), woodD, null), fline = mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 5), new THREE.MeshBasicMaterial({ color: '#ffffff' }), null, G, false);
const boot = new THREE.Group(); G.add(boot); { const m = toon('#5a3a2a'); const s = mesh(new THREE.CylinderGeometry(0.75, 0.7, 2, 12), m, [0, 0.4, 0], boot); const f = mesh(new THREE.SphereGeometry(0.85, 14, 10), m, [0.65, -0.6, 0], boot); f.scale.set(1.5, 0.8, 0.95); mesh(new THREE.BoxGeometry(2.7, 0.3, 1.3), toon('#2a1a14'), [0.55, -1.2, 0], boot); mesh(new THREE.TorusGeometry(0.75, 0.16, 6, 16), toon('#e8c48a'), [0, 1.4, 0], boot).rotation.x = Math.PI / 2; }
function link(m, a, b) { const p = V3(...a), q = V3(...b), d = q.clone().sub(p); m.position.copy(p).add(q).multiplyScalar(0.5); m.scale.set(1, d.length(), 1); m.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); }
const ring = mesh(new THREE.TorusGeometry(1, 0.22, 10, 36), new THREE.MeshToonMaterial({ color: '#efe6dc', gradientMap: grad, transparent: true }), null, G, false); ring.rotation.x = Math.PI / 2;
const shades = new THREE.Group(); V[TIMI].head.add(shades); { const m = toon('#1c1a24'); for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.6, 0.25), m); l.position.set(s * 0.56, 0.16, 1.36); l.rotation.y = s * 0.32; shades.add(l); } const b = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.16, 0.2), m); b.position.set(0, 0.28, 1.47); shades.add(b); }
const lavaLight = new THREE.PointLight('#ff7a2a', 0, 90, 1.2); G.add(lavaLight); lavaLight.position.set(0, VH + 6, 4);

// ---------- popcorn field ----------
const POPS = []; { const pr = mulberry(77); const inH = (s, l) => HSL.findIndex((h, k) => k < INNER && Math.hypot(h[0] - s, h[1] - l) < 5.8);
  for (let z = -70; z <= 70; z += 2.75) for (let x = -70 + (Math.round(z / 2.75) & 1) * 1.6; x <= 70; x += 3.2) { const s = x + (pr() - 0.5) * 1.6, l = z + (pr() - 0.5) * 1.6, r = Math.hypot(s, l), a = Math.atan2(l, s); if (r < 20 || r > 62.5 * outl(a) + 2) continue; const hk = inH(s, l); if (hk >= 0 && pr() < 0.55) continue; POPS.push({ s, l, y: hk >= 0 ? 8.9 + pr() * 1.3 : 1.5 + pr() * 1.5, k: 1.95 + pr() * 1.05 }); }
  for (let i = 0; i < 90; i++) { const a = pr() * 6.283; if (angD(a, Math.PI / 2) < 0.75) continue; const u = 0.05 + pr() * 0.8; const p = vpos(a, u, 0.9); POPS.push({ s: p[0], l: p[2], y: p[1], k: 1.5 + pr() * 0.8 }); }
  for (let i = 0; i < 230; i++) { const a = pr() * 6.283, r = 60 + pr() * 34, s = Math.cos(a) * r, l = Math.sin(a) * r; POPS.push({ s, l, y: 0.7, k: 1.2 + pr() * 0.9, out: 1 }); }
  POPS.forEach((p, i) => { p.T = 1.7 + pr() * 1.7; p.t0 = T_POP + 0.05 + Math.pow(pr(), 1.2) * 3.7; p.r = [pr() * 6, pr() * 6, pr() * 6]; }); }
const popI = new THREE.InstancedMesh(popGeo, popMat, POPS.length + 80); popI.frustumCulled = false; popI.castShadow = true; popI.receiveShadow = true; scene.add(popI);

// ---------- particle pools ----------
const CRN = 420; const crumbI = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), toon('#ffffff'), CRN); crumbI.frustumCulled = false; crumbI.castShadow = true; scene.add(crumbI);
const dropI = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#ffffff' }), CRN); dropI.frustumCulled = false; scene.add(dropI);
for (let i = 0; i < CRN; i++) { crumbI.setColorAt(i, C('#fff')); dropI.setColorAt(i, C('#fff')); }
const RCOL = [C('#6f5240'), C('#5c4337'), C('#8b674d')], WCOL = [C('#b8743e'), C('#8a5426'), C('#e8c48a')], LCOL = [C('#ff5410'), C('#ffb028'), C('#ffe27a'), C('#e8380c')], YCOL = [C('#ffc21f'), C('#ffe27a')];
const puffs = []; for (let i = 0; i < 130; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshToonMaterial({ color: '#e8d4b0', gradientMap: grad, transparent: true, depthWrite: false })); scene.add(m); puffs.push(m); }
const stars = []; for (let i = 0; i < 60; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex, depthTest: false })); s.renderOrder = 12; scene.add(s); stars.push(s); }
const fl1 = [], fl2 = []; for (let i = 0; i < 40; i++) { const a = new THREE.Mesh(new THREE.ConeGeometry(1, 2.4, 7), flameMat1), b = new THREE.Mesh(new THREE.ConeGeometry(0.6, 1.5, 7), flameMat2); scene.add(a); scene.add(b); fl1.push(a); fl2.push(b); }
// [t, [s,y,l], n, speed, up, size, colors, life, lava?]
const HB = HSL[5], dB = Math.hypot(...HB), DB = [-HB[0] / dB, -HB[1] / dB];       // Tim's house (door faces the volcano)
const ROOF = [0, 1, 2].map(k => HSL[k]);                                           // Bob's roofs, left to right
const SF = HSL[3], ST = HSL[4], SX = [SF[0] + 8.2, 0, SF[1] + 1.2];                  // Steve jumps from SF, misses ST
const BURSTS = [
  [T_ERUPT, [0, 1, 0], 110, 22, 24, 0.9, RCOL, 2], [T_ERUPT + 0.35, [0, 8, 0], 90, 24, 24, 0.9, RCOL, 2], [T_BURP, [0, VH, 0], 70, 18, 16, 0.7, WCOL, 1.8], [21.5, [0, VH, 2], 24, 10, 6, 0.5, WCOL, 1],
  [T_LAVA + 0.05, [0, VH, 0], 60, 11, 18, 0.7, LCOL, 1.8, 1], [T_LAVA + 0.5, [0, VH, 0], 60, 12, 20, 0.7, LCOL, 1.8, 1], [T_LAVA + 1, [0, VH, 0], 50, 12, 18, 0.7, LCOL, 1.8, 1],
  [41.15, [SX[0], 1, SX[2]], 40, 8, 13, 0.55, LCOL, 1.2, 1], [41.85, [SX[0], 1, SX[2]], 50, 9, 18, 0.55, LCOL, 1.3, 1], [45.95, [HB[0] + DB[0] * 8, 1.2, HB[1] + DB[1] * 8], 40, 9, 11, 0.5, LCOL, 1, 1],
  [54.2, [-21, 1.5, 47.5], 36, 6, 12, 0.5, LCOL, 1.1, 1],
  [59.12, [0, VH, 0], 26, 7, 14, 0.5, LCOL, 1, 1], [59.78, [0, VH, 0], 26, 7, 14, 0.5, LCOL, 1, 1], [60.43, [0, VH, 0], 34, 8, 15, 0.5, LCOL, 1, 1], [T_SPIT, [0, VH, 0], 50, 12, 17, 0.6, LCOL, 1.3, 1], [T_GULP, [0, VH, 0], 60, 10, 17, 0.6, LCOL, 1.3, 1],
  [T_POP, [0, VH, 0], 90, 18, 30, 0.7, LCOL, 2, 1], [T_KPOP, [0, 4.4, 74], 26, 7, 8, 0.2, YCOL, 0.7],
];
const PUFFS = [[T_ERUPT, [0, 0, 0], 22, 17, 4.5, '#cbb08c'], [T_ERUPT + 0.5, [0, 3, 0], 22, 22, 4.5, '#b09a80'], [21.45, [0, VH, 0], 12, 8, 1.4, '#e8d4b0'], [T_BURP, [0, VH, 0], 18, 8, 3.2, '#c9c0b8'], [T_POP, [0, VH, 0], 18, 9, 4, '#fff6e0'], [T_HOME, [-15, 2, 46], 12, 9, 2, '#fffaf0']];

// ---------- crowd: phases that only teleport on hard cuts ----------
const cr = mulberry(7); const CR_ = (a, b) => a + (b - a) * cr();
const TSL = D.trees.map(t => { const [x, z] = P(...t); return [x * U.x + z * U.z, x * A.x + z * A.z]; });
const pondS = pondX * U.x + pondZ * U.z, pondL = pondX * A.x + pondZ * A.z;
const inField = (s, l, m = 1) => { const p = SL(s, l); const [x0, z0] = P(D.field[0], D.field[1]), [x1, z1] = P(D.field[2], D.field[3]); return p.x > x0 - m && p.x < x1 + m && p.z > z0 - m && p.z < z1 + m; };
const free = (s, l) => HSL.every((h, k) => k === D.mikeH || Math.hypot(s - h[0], l - h[1]) > 8.6) && TSL.every(h => Math.hypot(s - h[0], l - h[1]) > 3.6) && Math.hypot(s - pondS, l - pondL) > 31 && !inField(s, l, 2) && Math.hypot(s, l) < 122;
const LANES = []; for (let i = 0; i < 140; i++) { const a = i / 140 * 6.283; let ok = true; for (let r = 28; r < 74; r += 2) { const s = Math.cos(a) * r, l = Math.sin(a) * r; if (HSL.some((h, k) => k !== D.mikeH && Math.hypot(s - h[0], l - h[1]) < 7.4) || inField(s, l, 0)) ok = false; } if (ok) LANES.push(a); }
const CW = []; const CROWD = []; for (let i = 0; i < N; i++) if (!SPECIAL.includes(i) && D.acts[i] !== 'farm') CROWD.push(i);
CROWD.forEach((i, k) => { const c = CW[i] = { k, mul: CR_(0.85, 1.15), ph: CR_(0, 9) }; let g = 0;
  do { const r = CR_(27, 100), a = CR_(0, 6.283); c.a = [Math.cos(a) * r, Math.sin(a) * r]; g++; } while ((!free(...c.a) || (Math.abs(c.a[0]) < 20 && c.a[1] > 0 && c.a[1] < 64)) && g < 400);
  c.b = c.a; for (let j = 0; j < 30; j++) { const b = [c.a[0] + CR_(-16, 16), c.a[1] + CR_(-16, 16)]; let ok = Math.hypot(...b) > 25 && !(Math.abs(b[0]) < 20 && b[1] > 0 && b[1] < 64); for (let q = 0; q <= 6; q++) if (!free(lerp(c.a[0], b[0], q / 6), lerp(c.a[1], b[1], q / 6))) ok = false; if (ok) { c.b = b; break; } } });
// gatherers around the new volcano
{ let k = 0; for (let row = 0; row < 4; row++) { const r = 28 + row * 3.1, n = 24 + row * 2; for (let j = 0; j < n; j++) { const a = Math.PI / 2 + (j - (n - 1) / 2) / n * 4.3 + (row % 2) * 0.05; const s = Math.cos(a) * r, l = Math.sin(a) * r; if (Math.abs(s) < 8.5 && l > 0) continue; if (HSL.some((h, q) => q !== D.mikeH && Math.hypot(s - h[0], l - h[1]) < 7.6)) continue; if (k < CROWD.length) CW[CROWD[k++]].ring = [s, l]; } } }
// runners on clear lanes, roof people, outside watchers
const ROOFH = [3, 4, 5, 6, 7, 8, 9, 10, 11, 0]; { let q = 0, rn = 0; CROWD.forEach((i, k) => { const c = CW[i]; if (k % 3 === 2 && q < 30) { const h = ROOFH[q % 10], slot = Math.floor(q / 10); c.roof = [h, [-3.4, 0, 3.4][slot]]; q++; } else { c.lane = LANES[(rn * 7) % LANES.length]; c.lr = 25 + Math.floor(rn / LANES.length) * 3.3 + (rn % 2) * 1.4; rn++; } }); }
{ let k = 0; for (let g = 0; g < 4000 && k < CROWD.length; g++) { const s = CR_(-62, 24), l = CR_(57, 92); const a = Math.atan2(l, s); if (Math.hypot(s, l) < 63 * outl(a) + 2.5 || !free(s, l) || (s > -20 && s < -3 && l > 54 && l < 76) || (s > -10 && s < 11 && l < 80)) continue; if (CROWD.slice(0, k).some(i => Math.hypot(CW[i].f[0] - s, CW[i].f[1] - l) < 2.7)) continue; CW[CROWD[k++]].f = [s, l]; } while (k < CROWD.length) CW[CROWD[k++]].f = [-200, 0]; }
const roofPos = (h, x) => { const [s, l] = HSL[h]; const r = Math.hypot(s, l); return [s - l / r * x, l + s / r * x]; };
const FARMERS = []; for (let i = 0; i < N; i++) if (D.acts[i] === 'farm') { const [x0, z0] = P(D.field[0], D.field[1]), [x1, z1] = P(D.field[2], D.field[3]); const x = CR_(x0 + 3, x1 - 3), z = CR_(z0 + 3, z1 - 3); CW[i] = { f: [x * U.x + z * U.z, x * A.x + z * A.z], ph: CR_(0, 9), farm: 1 }; }
const base = () => ({ s: 0, l: 0, y: 0, h: FW(Math.PI / 2), w: 0, sp: 0, roll: 0, fk: null, pose: null, bub: null, vis: true, sit: false, soot: 0, fat: 0 });
const face0 = (o, s = 0, l = 0) => { o.h = FW(Math.atan2(l - o.l, s - o.s)); };
function crowd(i, t) {
  const c = CW[i], o = base(); const bl = (t + c.ph) % 3.3 < 0.13;
  if (c.farm) { [o.s, o.l] = c.f; o.h = FW(c.ph); if (t < T_ERUPT) o.pose = 'farm'; else { face0(o); o.fk = t < 17 ? 'scared' : bl ? 'blink' : t > 72 ? 'happy' : 'blank'; if (t > 72) o.pose = 'cheer'; } return o; }
  if (t < 16.8) { const x = t < 14.3 ? t : 14.3; const L = Math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]); if (L > 1) { const T = L / 3.6, per = 2 * (T + 1.2); const q = (x + c.ph * 3) % per; const fwd = q < per / 2, qq = fwd ? q : q - per / 2; const k = clamp(qq / T, 0, 1); const a = fwd ? c.a : c.b, b = fwd ? c.b : c.a; o.s = lerp(a[0], b[0], k); o.l = lerp(a[1], b[1], k); o.h = FW(Math.atan2(b[1] - a[1], b[0] - a[0])); if (k < 1 && t < 14.3) { o.sp = 3.6; o.w = t * 6.5; } } else { [o.s, o.l] = c.a; o.h = FW(c.ph); }
    if (t > 14.3) { face0(o); o.fk = 'scared'; o.look = t > T_ERUPT + 0.3 ? 0.8 : 0; if (t > T_ERUPT) { o.pose = 'panic'; o.y = 1.6 * Math.abs(Math.sin((t - T_ERUPT) * 8 + c.ph)) * Math.exp(-(t - T_ERUPT) * 0.8); } } return o; }
  if (t < 33.0) { if (!c.ring) { o.vis = false; return o; } [o.s, o.l] = c.ring; face0(o); o.look = 0.7; o.fk = bl ? 'blink' : t < 21 ? 'blank' : t < 26 ? 'calm' : t > T_BURP ? 'scared' : 'blank'; if (t > T_EYES && t < 20.8) { o.y = 1.2 * Math.max(0, Math.sin((t - T_EYES - c.ph * 0.02) * 7)) * (t < T_EYES + 0.55 ? 1 : 0); o.fk = 'scared'; } if (i % 5 === 0 && t < 19.5) { o.bub = '?'; o.bt = t - 16.8 - (c.k % 7) * 0.1; } if (t > T_BURP && t < 29.6) { o.look = 1.2; o.pose = 'look'; } if (t > T_LAVA) { o.fk = 'scared'; o.pose = t > 32 ? 'panic' : null; } return o; }
  if (t < 37.5) { if (c.roof) { const st = 35.25 + (c.k % 10) * 0.12, p = roofPos(c.roof[0], c.roof[1]); const [hs, hl] = HSL[c.roof[0]]; const r = Math.hypot(hs, hl), g = [hs + hs / r * 9 - hl / r * c.roof[1], hl + hl / r * 9 + hs / r * c.roof[1]]; if (t < 35.2) { o.vis = false; return o; } if (t < st) { [o.s, o.l] = g; face0(o, hs, hl); o.fk = 'scared'; o.pose = 'panic'; return o; } const q = arc([g[0], 0, g[1]], [p[0], RIDGE, p[1]], 0.6, 60, t - st); [o.s, o.y, o.l] = q; o.fk = 'scared'; o.pose = 'panic'; if (t - st > 0.6) o.y += Math.abs(Math.sin(t * 9 + c.ph)) * 0.5; o.h = FW(Math.PI / 2 + Math.sin(c.ph) * 0.4); return o; }
    if (c.k % 3 < 2 && t < 35.2) { const q = [[-11, 5], [-7.5, 5.5], [0, 5], [7.5, 5.5], [11, 5], [-9, 9.5], [-4, 9], [4, 9.5], [9, 9]][Math.floor(c.k / 3) * 2 + c.k % 3]; if (q) { o.s = q[0]; o.l = 34 + (t - 33) * 11 - q[1]; o.sp = 13; o.w = t * 17 + c.ph; o.h = FW(Math.PI / 2); o.fk = 'scared'; o.pose = 'panic'; return o; } }
    const a = c.lane; if (angD(a, Math.PI / 2) < 0.3 && t < 35.2) { o.vis = false; return o; } const r = Math.max(c.lr + 2 + 10.5 * c.mul * Math.max(0, t - 32.6), lavaR(t + 0.35, a) + 3.4 + (c.k % 5) * 1.1); o.s = Math.cos(a) * r; o.l = Math.sin(a) * r; o.sp = t > 32.6 ? 13 : 0; o.w = t * 17 + c.ph; o.h = FW(t > 32.6 ? a : a + Math.PI); o.fk = 'scared'; o.pose = t > 32.2 ? 'panic' : null; if (r > 112 || !free(o.s, o.l) && r > 72) o.vis = false; return o; }
  if (t < T_FEED) { if (c.roof) { const p = roofPos(c.roof[0], c.roof[1]); if ((c.roof[0] === 3 && t < 43.3) || (c.roof[0] === 5 && t >= 43.3 && t < 46.4) || c.roof[0] === 0 && t < 40.4) { o.vis = false; } [o.s, o.l] = p; o.y = RIDGE + Math.abs(Math.sin(t * 8 + c.ph)) * 0.6; o.h = FW(Math.PI / 2 + Math.sin(c.ph) * 0.5); o.fk = t > 46.4 && t < 51 ? 'star' : 'scared'; o.pose = t > 46.4 && t < 51 ? 'cheer' : 'panic'; return o; }
    const a = c.lane, r = lavaR(t, a) + 4 + (c.k % 4) * 2.8; o.s = Math.cos(a) * r; o.l = Math.sin(a) * r; if (!free(o.s, o.l)) o.vis = false; face0(o); o.fk = t > 46.4 && t < 51 ? 'star' : bl ? 'blink' : 'blank'; if (t > 46.4 && t < 51) { o.pose = 'cheer'; o.y = Math.abs(Math.sin(t * 9 + c.ph)) * 0.9; } return o; }
  [o.s, o.l] = c.f; if (c.f[0] < -150) { o.vis = false; return o; } face0(o); o.look = 0.4; o.fk = bl ? 'blink' : 'calm';
  if (t < 62.7) { o.pose = t > 58.1 && t < 60.6 ? 'cheer' : null; if (o.pose) { o.fk = 'happy'; o.y = Math.abs(Math.sin(t * 8 + c.ph)) * 0.7; } if (t > T_SPIT) { o.fk = 'blank'; } }
  else if (t < 66.5) { o.pose = t > T_CORN ? 'cheer' : null; o.fk = 'happy'; if (o.pose) o.y = Math.abs(Math.sin(t * 8 + c.ph)) * 0.7; }
  else if (t < T_POP + 0.25) { o.fk = bl ? 'blink' : t > 68.4 ? 'scared' : 'blank'; }
  else if (t < 72.2) { o.look = 0.9; o.fk = 'scared'; o.pose = 'look'; }
  else { if (c.k % 3 === 0 && t > 76.4 || c.k % 4 === 0) { o.pose = 'munch'; o.eat = 1; const e = (t * 2.4 + c.ph) % 1; o.fk = e < 0.5 ? 'eat0' : 'eat1'; } else { o.pose = 'cheer'; o.fk = 'star'; o.y = Math.abs(Math.sin(t * 8 + c.ph)) * 1.0; } o.h = FW(Math.PI / 2 + Math.sin(c.ph * 3) * 0.8); if (t > 80.1) { o.h = FW(Math.PI / 2 + Math.sin(c.ph * 3) * 1.2); } if (c.k < 40 && t > 74.2) { const a = -0.4 + (c.k * 0.618 % 1) * 3.9, r = 27 + (c.k * 0.37 % 1) * 24; const s = Math.cos(a) * r, l = Math.sin(a) * r; if (!HSL.some((h, q) => q < INNER && Math.hypot(h[0] - s, h[1] - l) < 8) && Math.hypot(s + 15, l - 46) > 10) { o.s = s; o.l = l; o.y += 3.6; } } if (t >= 80.1 && o.l > 60 && Math.abs(o.s) < 45) o.vis = false; }
  return o;
}
// ---------- heroes ----------
const hopPath = (pts, t) => { for (let i = 0; i < pts.length - 1; i++) { const [t0, a] = pts[i], [t1, b] = pts[i + 1]; if (t < t1) { if (t <= t0) return { p: a, k: 0, air: 0 }; const hold = 0.14, T = t1 - t0 - hold; const x = t - t0 - hold; if (x < 0) return { p: a, k: 0, air: 0, sq: Math.sin((x + hold) / hold * Math.PI) }; return { p: arc(a, b, T, 62, x), k: x / T, air: 1 }; } } return { p: pts[pts.length - 1][1], k: 0, air: 0 }; };
const RF3 = ROOF.map(p => [p[0], RIDGE, p[1]]);
const BHOP = [[37.5, [RF3[0][0] - 4, RIDGE, RF3[0][1] - 2]], [38.4, [RF3[1][0] - 1, RIDGE, RF3[1][1]]], [39.25, [RF3[2][0], RIDGE, RF3[2][1]]], [40.35, [-6, 20, 42]]];
const surf = t => { const u = clamp((t - 46.4) / 1.75, 0, 1.0); const r = t < 48.15 ? lerp(6, 24, 0.35 * u + 0.65 * u * u) : 24 + (t - 48.15) * 13.6; const a = 0.12; const uu = r < VR0 ? (() => { let lo = 0, hi = 1; for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (vr(m) > r) lo = m; else hi = m; } return lo; })() : 0; const jy = t > 49.0 && t < 49.95 ? 8 * Math.sin((t - 49.0) / 0.95 * Math.PI) : 0; return { s: Math.cos(a) * r, l: Math.sin(a) * r + (r > 24 ? 3 * Math.sin((r - 24) * 0.09) : 0), y: Math.max(LAVA_Y, uu * VH + 1.1) + 0.35 + jy, r, jy, spin: t > 49.0 ? ss(49.0, 49.95, t) * 6.283 : 0 }; };
function hero(i, t) {
  const B = i === BOBI, o = base(); const bl = (t + (B ? 0 : 1.3)) % 2.7 < 0.12;
  if (t < 14.35) { o.s = B ? -4.6 : 4.8; o.l = 1.2; o.h = FW(B ? 0.75 : Math.PI - 0.8); o.sit = B; o.fk = bl ? 'blink' : B ? 'calm' : 'calm';
    if (B) { o.pose = 'hold1'; if (t > 8.5 && t < 10.5) o.fk = (t % 1.6) < 1.1 ? 'blank' : 'blink'; if (t > 7 && t < 8.5) o.fk = 'blank'; } else if (t > 10.5 && t < 12.6) { o.pose = 'point'; o.fk = 'happy'; }
    if (t > 12.9) { o.fk = 'scared'; o.bub = t < 14 ? '!' : null; o.bt = t - 12.95 - (B ? 0 : 0.15); o.y = Math.abs(Math.sin(t * 26)) * 0.18; } return o; }
  if (t < 16.8) { const a = [B ? -4.6 : 4.8, 0, 1.2], b = [B ? -12 : 4, 0, 50]; const q = arc(a, b, 1.75, 46, t - T_ERUPT + 0.02); [o.s, o.y, o.l] = q; o.pose = 'panic'; o.fk = 'scared'; o.roll = (t - T_ERUPT) * 8; o.soot = 0.85; o.air = 1; if (t > T_ERUPT + 1.75) { o.roll = 0; o.sit = true; o.fk = 'swirl'; o.stars = 1; o.pose = null; } return o; }
  if (t < T_LAVA) { o.s = B ? -3 : 3; o.l = 31; face0(o); o.h = FW(-Math.PI / 2 + (B ? 0.15 : -0.15)); o.look = t < 18.9 ? 0.7 : t > T_BURP ? 1.1 : 0.6; o.fk = bl ? 'blink' : 'blank'; o.soot = t < 20.8 ? 0.85 : 0; o.smoke = t < 20.8 ? 1 : 0; if (t > T_BURP) { o.fk = t > 30.4 ? (B ? 'blank' : 'happy') : 'blank'; if (!B && t > 29.9) o.pose = 'wave'; } return o; }
  if (t < 37.5) { if (t < 33) { o.s = B ? -5 : 5; o.l = 33; face0(o); o.look = 0.7; o.fk = 'scared'; o.pose = 'panic'; return o; } if (t < 35.2) { const r = 34 + (t - 33) * 11; o.s = (B ? -3 : 3) * 1.2; o.l = r; o.sp = 13; o.w = t * 17; o.h = FW(Math.PI / 2); o.fk = 'scared'; o.pose = 'panic'; return o; } o.vis = false; return o; }
  if (B && t < 40.4) { const q = hopPath(BHOP, t); [o.s, o.y, o.l] = q.p; o.h = FW(1.0); o.pose = q.air ? 'cheer' : 'land'; o.fk = q.air ? 'star' : 'happy'; if (t > 38.45 && t < 39.2) { o.roll2 = q.k * 6.283; } o.squash = q.sq || 0; return o; }
  if (!B && t >= 43.3 && t < 46.4) { const from = HSL[6], a = [from[0] + 2, RIDGE, from[1]], hit = [HB[0] + DB[0] * 6.1, 6.2, HB[1] + DB[1] * 6.1]; const Tj = 0.7, tj = 43.55; if (t < tj) { [o.s, o.y, o.l] = a; o.h = FW(Math.atan2(hit[2] - a[2], hit[0] - a[0])); o.sp = 12; o.w = t * 17; o.fk = 'happy'; return o; }
    if (t < tj + Tj) { [o.s, o.y, o.l] = arc(a, hit, Tj, 60, t - tj); o.h = FW(Math.atan2(-DB[1], -DB[0])); o.pose = 'cheer'; o.fk = 'happy'; return o; }
    const x = t - tj - Tj; o.h = FW(Math.atan2(-DB[1], -DB[0])); if (x < 0.95) { o.s = hit[0]; o.l = hit[2]; o.y = lerp(6.2, 2.0, ss(0.25, 0.9, x)); o.pose = 'flat'; o.splat = 1; o.fk = 'swirl'; o.stars = 1; return o; }
    const d = doorAt(t); o.s = d.p[0]; o.l = d.p[2]; o.y = d.p[1] + 0.25 + (1 - d.k) * 1.4; o.h = FW(0.95); o.fk = x > 1.45 ? 'happy' : 'scared'; o.pose = x > 1.45 ? 'surf' : 'panic'; return o; }
  if (!B && t >= 46.4 && t < 51) { const q = surf(t); o.s = q.s; o.l = q.l; o.y = q.y + 0.2; o.h = FW(0.95 + q.spin); o.pose = 'surf'; o.fk = t > 48.6 ? 'star' : 'happy'; o.shades = 1; return o; }
  if (B && t >= 46.4 && t < 51) { const q = surf(t); const x = t - 48.9; o.s = 50; o.l = 21; o.y = 0; const r = 64; o.s = 54; o.l = -12.5; o.vis = t > 48.6; o.y = RIDGE; o.h = FW(Math.PI / 2 + 0.4); o.fk = 'star'; o.pose = 'cheer'; o.y += Math.abs(Math.sin(t * 9)); return o; }
  if (t < T_FEED) { o.vis = false; return o; }
  if (t < 80.1) { o.s = B ? -2.4 : -7.2; o.l = B ? 69 : 71; face0(o); o.fk = bl ? 'blink' : 'calm'; o.look = 0.4; if (t < 58.7) { if (!B) { o.pose = 'push'; o.h = FW(Math.PI); o.s = -8.2; o.l = 66; } } else if (t < 62.7) { if (!B && t < T_SPIT) { o.pose = 'cheer'; o.fk = 'happy'; } if (t > T_SPIT) o.fk = 'blank'; }
    else if (t < 66.5) { if (!B) { o.s = -8; o.l = 68.5; o.h = FW(Math.PI + 0.9 - 1.4 * ss(T_CORN - 0.2, T_CORN, t)); if (t < T_CORN - 0.1) { o.h = FW(Math.PI / 2 + 0.2); o.fk = 'star'; o.pose = t < 63.6 ? 'cheer' : 'push'; if (t > 63.6) o.h = FW(Math.PI); } else { o.pose = 'cheer'; o.fk = 'happy'; face0(o); } } else { o.h = FW(Math.PI - 0.6); o.fk = t < 63.6 ? 'blank' : 'scared'; } }
    else if (t < T_POP) { o.s = B ? -2.6 : 2.6; o.l = 66; o.fk = t > 68.4 ? 'scared' : bl ? 'blink' : 'blank'; }
    else { o.s = B ? -2.6 : 2.6; o.l = 66; if (t < 72.2) { o.fk = 'scared'; o.look = 0.9; } else { o.h = FW(Math.PI / 2 + (B ? 0.2 : -0.2)); o.fk = 'star'; o.pose = 'cheer'; o.y = Math.abs(Math.sin(t * 8 + i)); if (!B) { o.fk = (t * 3) % 1 < 0.5 ? 'eat0' : 'eat1'; o.pose = 'munch'; o.eat = 1; } } }
    return o; }
  // the kernel, again
  const K = t - T_NOM; if (B) { o.s = -4.6; o.l = 75.2; o.h = FW(0.75); o.sit = true; o.pose = 'hold1'; o.fk = t < 82.9 ? (bl ? 'blink' : 'sad') : t < T_KPOP ? 'sad' : t < T_NOM + 0.25 ? 'star' : bl ? 'blink' : 'blank'; if (t > T_KPOP && t < T_NOM) o.y = Math.abs(Math.sin(t * 10)) * 0.4; if (t > 86.4) o.h = FW(1.15); return o; }
  const inn = ss(T_NOM - 0.45, T_NOM - 0.1, t) * (1 - ss(T_NOM + 0.25, T_NOM + 0.6, t)); o.s = lerp(5.4, 2.6, inn); o.l = 75.4; o.y = inn * 0.3; o.h = FW(Math.PI - lerp(0.8, 0.35, inn)); o.fat = 0.8; o.fk = t < T_NOM - 0.4 ? ((t * 2) % 1 < 0.5 ? 'eat0' : 'eat1') : t < T_NOM ? 'eat1' : t < 86.9 ? ((t * 4) % 1 < 0.5 ? 'eat0' : 'eat1') : 'happy'; o.pose = t < T_NOM - 0.5 ? 'munch' : null; o.eat = t < T_NOM - 0.5 ? 1 : 0; o.lean = inn * 0.5; if (t > T_KPOP && t < T_NOM - 0.4) o.fk = 'star'; return o;
}
function doorAt(t) { const x = t - 45.2; const k = clamp(x / 0.35, 0, 1); const r = 5.2 + k * 2.9 + Math.max(0, x - 0.35) * 3.2; return { p: [HB[0] + DB[0] * r, lerp(2.2, LAVA_Y + 0.25, k) + (k >= 1 ? 0.12 * Math.sin(t * 7) : 0), HB[1] + DB[1] * r], k: k * k }; }
// Mike's house on the crater
const houseAt = t => { if (t < 20.8) return null; if (t < 21.45) return { y: VH + 1 + 26 * (1 - (t - 20.8) / 0.65) ** 1, rx: 0 }; if (t < T_BURP) { const x = t - 21.45; return { y: VH + 1, sq: 1 - 0.18 * Math.exp(-x * 7) * Math.cos(x * 24) }; } if (t >= 29.6 && t < 31) { const x = t - 29.6; return { y: 190 + x * 60, s: -62 - x * 8, l: -290 - x * 40, rx: x * 4, rz: x * 3, sc: 2.2 }; } if (t < 29.6) { const x = t - T_BURP; return { y: VH + 1 + 78 * x + 8 * x * x, s: 24 * x * x, l: -55 * x, rx: x * 3.2, rz: x * 2.1 }; } if (t < 77.9) return null; const x = t - T_HOME; return x < 0 ? { y: 2.6 - 78 * x, s: -15, l: 46, rx: 0, rz: x * 2 } : { y: 2.6, s: -15, l: 46, sq: 1 - 0.25 * Math.exp(-x * 5) * Math.cos(x * 18) }; };
function mike(t) { const o = base(); const h = houseAt(t); if (t < 20.8) { o.s = -24; o.l = 30; face0(o); o.fk = 'blank'; return o; }
  if (t < T_BURP) { o.s = 3.2; o.l = 6.7; o.y = VH + 1.1; o.h = FW(Math.PI / 2 - 0.2); if (t < 21.45) { o.vis = false; } else if (t < 24) { o.s = 3.3; o.h = FW(Math.PI / 2 + 0.35); o.y += 5 * Math.max(0, Math.sin((t - 21.45) / 0.4 * Math.PI)) * (t < 21.85 ? 1 : 0); o.fk = 'happy'; o.pose = t < 23 ? 'wave' : 'cheer'; } else { o.s = 3.4; const hot = t > 24.9; o.fk = hot ? (t > 25.6 ? 'scared' : 'blank') : 'happy'; if (hot) { o.y += Math.abs(Math.sin((t - 24.9) * 11)) * 1.5; o.foot = 1; o.pose = t > 25.6 ? 'panic' : null; } } return o; }
  if (t > 29.6 && t < 31) { o.vis = false; return o; } if (t < 31 && h) { o.s = (h.s || 0) + 0.5; o.l = (h.l || 0) + 6; o.y = h.y - 4.5; o.pose = 'up'; o.fk = 'scared'; o.roll = -0.5; return o; }
  if (h) { o.s = -15 + 3.4; o.l = 46 + 6.6; o.y = h.y - 0.1 + (t > T_HOME ? 0 : 0); if (t < T_HOME) { o.y = h.y; } o.fk = t < T_HOME + 0.2 ? 'scared' : 'happy'; o.pose = t < T_HOME ? 'up' : 'cheer'; return o; } o.vis = false; return o; }
function steve(t) { const o = base(); if (t < T_LAVA) { [o.s, o.l] = [24, 29]; if (t < 16.8) { o.vis = false; } face0(o); o.fk = 'blank'; return o; } if (t < 40.4) { o.vis = false; return o; }
  if (t < 43.3) { const a = [SF[0] + 1, RIDGE, SF[1]]; const tj = 40.75; if (t < tj) { [o.s, o.y, o.l] = a; o.h = FW(0.6); o.fk = 'happy'; o.squash = ss(40.5, 40.75, t); return o; } if (t < 41.15) { [o.s, o.y, o.l] = arc(a, [SX[0], 1, SX[2]], 0.4, 70, t - tj); o.h = FW(0.6); o.pose = 'cheer'; o.fk = t > 40.95 ? 'scared' : 'happy'; return o; } if (t < 41.85) { o.s = SX[0]; o.l = SX[2]; o.y = -1.9 + 0.1 * Math.sin(t * 40); o.h = FW(Math.PI / 2 - 0.1); o.fk = 'blank'; return o; } const x = t - 41.85; o.s = SX[0] + x * 4; o.l = SX[2]; o.y = 40 * x - 4 * x * x; o.h = FW(Math.PI / 2 + x * 12); o.fk = 'scared'; o.pose = 'up'; o.butt = 1; return o; }
  if (t < T_FEED) { o.vis = false; return o; } if (t < 58.7) { o.s = -19; o.l = 67; o.h = FW(0.2); o.fk = 'happy'; o.pose = 'cheer'; return o; }
  if (t < T_SPIT) { const q = itemAt(2, t); if (t > 59.5 + FLY) { o.vis = false; return o; } [o.s, o.y, o.l] = q; o.y -= 1; o.roll = t > 59.5 ? (t - 59.5) * 9 : 0; o.fk = 'scared'; o.pose = 'up'; o.h = FW(Math.PI / 2); return o; }
  o.soot = t < 72.2 ? 0.9 : 0; if (t < 62.1) { [o.s, o.y, o.l] = arc([0, VH, 1], [4.5, 0, 63], 1.12, 62, t - T_SPIT); o.roll = (t - T_SPIT) * 11.2; o.fk = 'scared'; o.pose = 'up'; o.h = FW(Math.PI / 2); o.smoke = 1; return o; }
  o.s = 4.5; o.l = t < 66 ? 63 : 75; if (t > 66) o.s = 12; o.sit = t < 66; o.h = FW(Math.PI / 2 + 0.1); o.fk = t < 62.5 ? 'swirl' : 'blank'; o.stars = t < 64; o.smoke = t < 66; if (t > 66) { face0(o); if (t > 72) { o.fk = 'star'; o.pose = 'cheer'; o.h = FW(Math.PI / 2); } } return o; }
function fisher(t) { const o = base(); const [s, l] = ROOF[2]; if (t < T_LAVA) { o.s = -14; o.l = 33; face0(o); o.fk = 'blank'; if (t < 16.8) o.vis = false; return o; } if (t < 40.4) { o.vis = false; return o; } if (t < T_FEED) { o.s = s; o.l = l + 1.2; o.y = RIDGE - 0.9; o.sit = true; o.h = FW(Math.PI / 2 - 0.15); o.pose = 'hold'; o.fk = t < 54.1 ? ((t + 1) % 1.9 < 0.15 ? 'blink' : 'calm') : t < 54.9 ? 'star' : 'blank'; return o; } o.s = -24; o.l = 66; face0(o); o.fk = t > 72 ? 'star' : 'calm'; if (t > 72) { o.pose = 'cheer'; o.h = FW(Math.PI / 2); } return o; }
function state(i, t) { if (i === BOBI || i === TIMI) return hero(i, t); if (i === MIKEI) return mike(t); if (i === STEVEI) return steve(t); if (i === FISH) return fisher(t); return crowd(i, t); }

// ---------- text helpers ----------
function txt(s, x, y, size, col, a = 1, lw = null) { octx.save(); octx.globalAlpha = a; octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = lw ?? size * 0.17; octx.strokeStyle = '#22161e'; octx.strokeText(s, x, y); octx.fillStyle = col; octx.fillText(s, x, y); octx.restore(); }
function shadowTxt(s, x, y, size, col) { octx.save(); octx.globalAlpha = 0.35; octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = size * 0.17; octx.strokeStyle = '#000'; octx.strokeText(s, x + 4, y + 8); octx.restore(); txt(s, x, y, size, col); }

// ---------- shots ----------
let FOCUS = V3(0, 0, 0), shakeAmt = 0;
const cam = (pos, look, fov = 38) => { if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); } camera.position.copy(pos); camera.lookAt(look); FOCUS.copy(look); };
const SHOTS = [1.9, 3.65, 4.45, 5.2, 7.0, 8.5, 10.5, 12.6, 14.4, 16.8, 18.9, 20.8, 24.0, 26.2, 27.8, 29.6, 31.4, 33.0, 35.2, 37.5, 40.4, 43.3, 46.4, 48.6, 51.0, 54.15, 55.9, 58.7, 60.7, 62.7, 64.4, 66.5, 68.4, 70.0, 72.2, 74.2, 76.4, 78.0, 80.1, 82.8, 84.9, 86.5];
const shotN = t => { const i = SHOTS.findIndex(x => t < x); return i < 0 ? SHOTS.length : i; };
function shot(t, st) {
  const n = shotN(t), a = n ? SHOTS[n - 1] : 0, b = SHOTS[n] ?? TOTAL, k = (t - a) / (b - a);
  switch (n) {
    case 0: { const q = surf(st); return cam(SL(q.s + lerp(15, 13, k), q.l + 9, q.y + 0.5), SL(q.s - 3, q.l - 1, q.y + 4.2), 58); }
    case 1: { const q = surf(st); return cam(SL(q.s + 9, q.l + lerp(25, 22, k), 5), SL(q.s - 1.5, q.l, q.y * 0.6 + 5), 55); }
    case 3: return cam(SL(lerp(-60, -48, k), lerp(190, 160, k), lerp(230, 190, k)), SL(0, 10, 0));
    case 4: return cam(SL(lerp(1.5, 0, k), lerp(46, 42, k), 13), SL(0, 1, 5.2));
    case 5: return cam(SL(0.6, lerp(15, 12.5, k), 6.4), SL(-0.8, 0.6, 4.2));
    case 6: return cam(SL(3.2, lerp(21, 18.5, k), 6.5), SL(-4, 1.2, 4.5));
    case 7: return cam(SL(-1, lerp(40, 36, k), 9), SL(0.6, 1, 5.2));
    case 8: return cam(SL(lerp(6, 3, k), lerp(36, 33, k), 22), SL(0, 1, 3));
    case 9: return cam(SL(-18, lerp(86, 96, k), lerp(20, 26, k)), SL(0, 0, lerp(10, 17, ss(0, 0.5, k))), 46);
    case 10: return cam(SL(0, lerp(52, 49, k), 3.2), SL(0, 12, lerp(13, 14, k)), 54);
    case 11: return cam(SL(0, lerp(62, 54, k), 17), SL(0, 8, 14), 42);
    case 12: return cam(SL(lerp(-34, -26, k), 64, 42), SL(0, 2, 26), 42);
    case 13: return cam(SL(lerp(14, 12, k), lerp(37, 33, k), VH + 11), SL(2, 4, VH + 5));
    case 14: return cam(SL(lerp(2, 0, k), lerp(64, 56, k), 24), SL(0, 6, lerp(19, 21, k)), 42);
    case 15: { const h = houseAt(t); return cam(SL(20, 74, 9), SL(0, 0, lerp(30, 50, ss(0.1, 0.9, k))), 60); }
    case 16: return cam(SL(0, 42.5, 4.4), SL(0, 8, 19.5), 64);
    case 17: return cam(SL(lerp(20, 16, k), lerp(64, 60, k), 33), SL(0, 2, 17), 44);
    case 18: return cam(SL(lerp(-8, -4, k), lerp(84, 88, k), 18), SL(0, 34, 6), 46);
    case 19: return cam(SL(lerp(44, 41, k), 66, 25), SL(31, 34, 7), 44);
    case 20: { const q = hero(BOBI, t); const s = lerp(-44, -17, ss(37.6, 39.7, t)); return cam(SL(s + 5, 74, 20), SL(s, 34, 12.5), 40); }
    case 21: return cam(SL(SX[0] + 3, 72, lerp(17, 16, k)), SL(lerp(SX[0] - 5, SX[0] - 0.5, ss(40.7, 41.1, t)), 36, t > 41.85 ? lerp(8, 17, ss(41.85, 42.5, t)) : 8), 42);
    case 22: { const z = ss(44.1, 44.5, t); return cam(SL(HB[0] + DB[0] * 34 + 19, HB[1] + DB[1] * 34 + 9, 15), SL(HB[0] + DB[0] * 6 - lerp(5, 1, z), HB[1] + DB[1] * 6, lerp(8, 5.2, z)), lerp(56, 40, z)); }
    case 23: { const q = surf(t); return cam(SL(q.s + 22, q.l + 19, q.y + 8), SL(q.s - 3.5, q.l - 1, q.y + 3), 46); }
    case 24: { const q = surf(t); return cam(SL(q.s + 10, q.l + 30, 12), SL(q.s - 0.5, q.l, q.jy * 0.65 + 4.6), 44); }
    case 25: return cam(SL(lerp(-11, -13, k), 80, 17), SL(-20, 40, 9.4), 40);
    case 26: return cam(SL(-15, lerp(72, 68, k), 14), SL(-19.2, 40, 12.2), 38);
    case 27: return cam(SL(lerp(-14, -15, k), lerp(122, 114, k), 21), SL(-5.5, 40, 12.5), 42);
    case 28: return cam(SL(lerp(5, 3, k), lerp(58, 54, k), 37), SL(0, 4, 20), 42);
    case 29: return cam(SL(lerp(8, 6, k), 98, 12), SL(2.5, 62, lerp(13, 8.5, ss(0.1, 0.65, k))), 46);
    case 30: return cam(SL(-3, lerp(101, 98, k), 13), SL(-11, 68, 6.2), 42);
    case 31: { const q = itemAt(3, Math.min(t, T_GULP - 0.2)); return cam(SL(lerp(12, 9, k), lerp(66, 56, k), lerp(26, 34, k)), SL(q[0] * 0.5, 4, 21), 44); }
    case 32: return cam(SL(lerp(2, 0, k), 44, 8.5), SL(0, 66, 4.4), 42);
    case 33: return cam(SL(0, lerp(58, 47, k), 19), SL(0, 8, 14.5), 42);
    case 34: return cam(SL(-14, lerp(118, 126, k), 34), SL(0, 10, 30), 52);
    case 35: return cam(SL(lerp(5, 3, k), lerp(94, 91, k), 11), SL(0, 66, 7), 44);
    case 36: return cam(SL(lerp(-20, -6, k), lerp(128, 120, k), 62), SL(0, 8, 8), 44);
    case 37: return cam(SL(lerp(12, 4, k), 74, 15), SL(0, 40, 7), 42);
    case 38: return cam(SL(-6, lerp(86, 83, k), 19), SL(-14, 46, 8.5), 42);
    case 39: return cam(SL(lerp(1, 0, k), lerp(116, 112, k), 13), SL(0, 74, 6.6), 38);
    case 40: return cam(SL(0.8, lerp(88, 86, k), 14.5), SL(-0.9, 74.4, 4.4), 38);
    case 41: return cam(SL(0.9, lerp(104, 102, k), 18), SL(0.5, 74.6, 4.6), 35);
    default: return cam(SL(1.2, lerp(96, 93, k), 7.5), SL(-2.6, 75, 4.9), 36);
  }
}
// ---------- overlay ----------
const W_ = '#ffffff', Y_ = '#ffd84a', O_ = '#ff8a3a', R_ = '#ff5a3a', B_ = '#7fc8ff';
const CAP = [
  [0.15, 3.5, [['WHAT IF I GREW A', W_, 84], ['VOLCANO HERE?', O_, 118]]],
  [5.2, 6.8, [['So this is', W_, 80], ['BOB.', Y_, 120]]], [6.95, 8.35, [['Trying to pop ONE', W_, 80], ['kernel of corn', Y_, 100]]],
  [8.6, 10.35, [["He's been at it", W_, 80], ['for SIX DAYS', O_, 112]]], [10.65, 12.4, [['Tim says the fire', W_, 80], ['is too SMALL', B_, 112]]],
  [12.65, 14.3, [['So I thought, okay.', W_, 80], ["I'LL HELP.", Y_, 116]]],
  [16.9, 18.75, [['Maybe I helped', W_, 80], ['a little TOO much', O_, 98]]], [19.15, 20.7, [['Also,', W_, 84], ['it has a FACE.', Y_, 116]]],
  [20.9, 22.35, [['Nobody knew', W_, 84], ['what it was.', W_, 96]]], [22.35, 23.95, [['So Mike built', W_, 80], ['a HOUSE on it', '#ff9ab8', 108]]],
  [24.15, 26.1, [['Great view.', W_, 84], ['Nice WARM floors.', O_, 98]]], [26.3, 27.8, [['Then the volcano', W_, 80], ['BURPED.', O_, 124]]],
  [29.6, 31.3, [['Mike moved out', '#ff9ab8', 92], ['pretty fast.', W_, 90]]], [31.55, 32.9, [['And then came', W_, 84], ['the LAVA', R_, 130]]],
  [33.1, 35.2, [['The whole town played', W_, 74], ['THE FLOOR IS LAVA', O_, 98]]], [35.3, 37.35, [['Except, you know,', W_, 80], ['with LAVA.', R_, 116]]],
  [37.65, 39.5, [["Turns out Bob's", W_, 80], ['AMAZING at it', Y_, 112]]], [41.2, 42.5, [['Steve', '#8ff05a', 104], ['is not.', W_, 100]]],
  [43.55, 45.05, [['Tim missed the roof', B_, 80], ['COMPLETELY', W_, 112]]], [45.05, 46.4, [['so he grabbed', W_, 80], ['a DOOR', Y_, 124]]],
  [46.7, 48.9, [['And honestly?', W_, 76], ["He's kind of INCREDIBLE", Y_, 84]]],
  [51.1, 53.0, [['Meanwhile this guy', W_, 80], ['went FISHING.', B_, 108]]], [53.0, 54.1, [['In', W_, 80], ['LAVA.', R_, 130]]], [54.7, 55.8, [['He caught', W_, 84], ['a BOOT.', Y_, 120]]],
  [56.1, 57.5, [['They figured it was', W_, 76], ['just HUNGRY', O_, 112]]], [57.5, 58.65, [['so they', W_, 80], ['FED it.', Y_, 120]]],
  [58.75, 59.4, [['A chair.', W_, 110]]], [59.4, 60.0, [['A turnip.', '#e08adf', 110]]], [60.0, 60.75, [['Steve.', '#8ff05a', 124]]], [61.2, 62.6, [['It gave', W_, 84], ['Steve BACK.', '#8ff05a', 112]]],
  [62.85, 64.5, [['Then Tim threw in', B_, 80], ['ALL the corn.', Y_, 112]]], [64.5, 66.4, [['The entire', W_, 80], ['WINTER SUPPLY', Y_, 104]]],
  [66.7, 68.9, [['And it got really,', W_, 80], ['really quiet.', W_, 92]]],
  [70.9, 72.15, [['It was', W_, 84], ['POPCORN', Y_, 136]]], [72.3, 74.1, [['200 TONS', Y_, 120], ['of popcorn!', W_, 88]]],
  [74.3, 76.4, [['It buried the lava.', W_, 80], ['It buried the TOWN.', O_, 92]]], [76.4, 78.0, [['And nobody', W_, 80], ['complained.', Y_, 104]]],
  [78.2, 80.0, [["Even Mike's house", '#ff9ab8', 82], ['CAME BACK', W_, 112]]],
  [80.25, 81.2, [['And', W_, 80], ['BOB?', Y_, 120]]], [81.2, 82.75, [['His kernel still', W_, 80], ["hadn't popped.", Y_, 98]]],
  [83.3, 84.8, [['Oh wait.', W_, 84], ['THERE it goes!', Y_, 108]]], [85.9, 87.7, [['Aaand Tim', B_, 96], ['ATE IT.', W_, 124]]],
];
function nameTag(name, i, st, t, t0, col = '#ffd84a', hh = 7.4) {
  const q = state(i, st); const p = SL(q.s, q.l, q.y + hh).project(camera); if (p.z > 1) return; const x = (p.x + 1) / 2 * SW, y = (1 - p.y) / 2 * SH;
  octx.save(); octx.translate(x, y - 30); const sc = backOut((t - t0) / 0.25) * 0.85; octx.scale(sc, sc); octx.fillStyle = col; octx.strokeStyle = '#22161e'; octx.lineWidth = 6; const w = name.length > 4 ? 115 : 95; octx.beginPath(); octx.roundRect(-w, -34, 2 * w, 68, 34); octx.fill(); octx.stroke();
  octx.beginPath(); octx.moveTo(-14, 32); octx.lineTo(0, 54); octx.lineTo(14, 32); octx.fill(); octx.stroke(); octx.fillRect(-16, 26, 32, 9); txt(name, 0, 2, 48, '#2a1e1e', 1, 0.1); octx.restore();
}
function drawOverlay(t) {
  const st = simTime(t);
  if (t >= COLD && t < CARD) { octx.fillStyle = '#000'; octx.fillRect(0, 0, SW, SH); const k = backOut((t - COLD) / 0.2); octx.save(); octx.translate(SW / 2, SH / 2); octx.scale(k, k); txt('3 HOURS EARLIER...', 0, 0, 84, '#ffffff', 1, 10); octx.restore(); return; }
  const g = octx.createRadialGradient(SW / 2, SH / 2, SH * 0.35, SW / 2, SH / 2, SH * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.28)'); octx.fillStyle = g; octx.fillRect(0, 0, SW, SH);
  if (t > 5.3 && t < 7.0) { nameTag('BOB', BOBI, st, t, 5.3); if (t > 5.8) nameTag('TIM', TIMI, st, t, 5.8, '#7fc8ff'); }
  if (t > 22.0 && t < 23.9) nameTag('MIKE', MIKEI, st, t, 22.0, '#ff9ab8'); if (t > 40.45 && t < 41.8) nameTag('STEVE', STEVEI, st, t, 40.45, '#8ff0a0');
  for (const [t0, t1, lines] of CAP) { if (t < t0 || t >= t1) continue; lines.forEach(([s, col, size], j) => { const k = (t - t0 - j * 0.12) / 0.25; if (k <= 0) return; const o = t > t1 - 0.12 ? Math.max(0, (t1 - t) / 0.12) : 1; octx.save(); octx.translate(SW / 2, [320, 400][j]); const sc = backOut(k) * o; octx.scale(sc, sc); shadowTxt(s, 0, 0, Math.round(size * 0.76), col); octx.restore(); }); }
  const fl = t > 3.4 && t < COLD ? (t - 3.4) / 0.25 : t >= T_ERUPT && t < T_ERUPT + 0.18 ? 0.6 * (1 - (t - T_ERUPT) / 0.18) : t >= T_POP && t < T_POP + 0.2 ? 0.7 * (1 - (t - T_POP) / 0.2) : 0; if (fl > 0) { octx.fillStyle = `rgba(255,245,225,${fl})`; octx.fillRect(0, 0, SW, SH); }
  if (t > TOTAL - 0.2) { octx.fillStyle = `rgba(0,0,0,${(t - TOTAL + 0.2) / 0.2})`; octx.fillRect(0, 0, SW, SH); }
}

// ---------- update ----------
const _o = new THREE.Object3D();
function update(t, vt) {
  shakeAmt = 0; const quake = (t0, amp, dur) => { const a = t - t0; if (a >= 0 && a < dur) shakeAmt = Math.max(shakeAmt, amp * (1 - a / dur)); };
  quake(T_ERUPT, 1.4, 1.6); quake(21.45, 0.5, 0.4); quake(T_BURP, 1.1, 0.7); quake(T_LAVA, 0.5, 1.2); quake(T_SPIT, 0.5, 0.4); quake(T_POP, 1.6, 1.2); quake(T_HOME, 0.6, 0.5); quake(44.25, 0.6, 0.3); if (t > 12.8 && t < T_ERUPT) shakeAmt = 0.12 + 0.25 * ss(12.8, T_ERUPT, t); if (t > 68.6 && t < T_POP) shakeAmt = 0.35 * ss(68.6, T_POP, t);
  uT.value = t; uCool.value = ss(71, 76, t);
  const hot = ss(T_LAVA, T_LAVA + 2, t) * (1 - ss(70, 72, t)), ash = (ss(T_ERUPT, T_ERUPT + 0.6, t) * 0.5 + hot * 0.5) * (1 - ss(70, 72, t));
  scene.background.copy(C('#8fd3ff')).lerp(C('#ffb27a'), hot * 0.75); scene.fog.color.copy(scene.background); sun.color.copy(C('#fff4dd')).lerp(C('#ffc890'), hot); sun.intensity = 2.4 - ash * 0.35; hemi.intensity = 1.6 - ash * 0.15; hemi.groundColor.copy(C('#6a8f5a')).lerp(C('#ff7a3a'), hot * 0.8);
  // volcano
  const g = ss(T_ERUPT, T_ERUPT + 1.1, t); const ov = t > T_ERUPT && t < T_ERUPT + 2 ? 0.1 * Math.exp(-(t - T_ERUPT - 0.75) * 3) * Math.sin((t - T_ERUPT - 0.75) * 13) * (t > T_ERUPT + 0.75 ? 1 : 0) : 0; let sx = 1, sy = 1 + ov;
  const puffK = Math.max(ss(26.2, T_BURP - 0.05, t) * (t < T_BURP ? 1 : 0), ss(60.5, T_SPIT, t) * (t < T_SPIT ? 1 : 0) * 0.6, ss(68.4, T_POP, t) * (t < T_POP ? 1 : 0) * 1.5); sx += puffK * 0.075 + puffK * 0.012 * Math.sin(t * 40); sy -= puffK * 0.05; for (const tb of [T_BURP, T_SPIT, T_POP, 21.45, T_GULP]) { const a = t - tb; if (a > 0 && a < 1) { sy += 0.1 * Math.exp(-a * 5) * Math.cos(a * 18) * (tb === 21.45 || tb === T_GULP ? -0.6 : 1); } } if (t > 59 && t < 60.5 || t > T_GULP && t < 66.5) sy += 0.015 * Math.sin(t * 31); if (t > 16.8) { sy += 0.006 * Math.sin(t * 2.4); }
  vol.visible = g > 0.001; vol.scale.set((0.3 + 0.7 * g) * sx, Math.max(0.01, g) * sy, (0.3 + 0.7 * g) * sx);
  const vf = volFace(t); vfaceMat.userData.m.visible = !!vf; if (vf && vfaceMat.map !== VF[vf]) { vfaceMat.map = VF[vf]; vfaceMat.needsUpdate = true; } if (vf) { const on = backOut((t - 18.9) / 0.25); vfaceMat.opacity = clamp(on, 0, 1); }
  streams.forEach((m, k) => { m.visible = t > T_LAVA + 0.15; m.material.uniforms.uCut.value = 36 * clamp((t - T_LAVA - 0.2 - (k > 1 && k < 4 ? 0.35 : 0)) / 1.3, 0, 1); }); craterL.visible = t > 15.2; craterL.position.y = VH - 1.5 + ss(T_LAVA - 0.3, T_LAVA + 0.2, t) * 1.6; setPool(t); lavaLight.intensity = t > 15 ? 25 + hot * 70 : 0;
  const campT = t >= 80.1 ? 1 : 0; const cz = campT ? 74 : 0; const campOn = t < T_ERUPT || campT; fireGroup.visible = campOn; fireGroup.position.copy(SL(0, cz)); fireGroup.scale.setScalar(0.62); flames.forEach((f, k) => f.scale.set(1, 0.75 + 0.16 * Math.sin(t * 14 + k * 2), 1)); fireLight.intensity = campOn ? 14 : 0;
  camp.visible = campOn; camp.position.set(0, 0, cz); const kt = T_KPOP; const tip = [-0.2, 4.15 + Math.sin(t * 2) * 0.06, 0.4], hnd = [-3.35, 2.6 - (campT ? 0 : 0), 2.1]; link(stick, hnd, tip); kernel.visible = t < kt || !campT; const jig = campT ? ss(81.8, kt, t) : 0; kernel.position.set(tip[0] + Math.sin(t * 55) * 0.1 * jig, tip[1] + 0.35 + Math.abs(Math.sin(t * 31)) * 0.18 * jig, tip[2]); kernel.scale.setScalar(1 + jig * 0.3);
  popOne.visible = campT && t >= kt && t < T_NOM; if (popOne.visible) { const s = 0.95 * backOut((t - kt) / 0.28); popOne.scale.setScalar(s); popOne.position.set(tip[0], tip[1] + 0.45 + 1.6 * Math.max(0, Math.sin((t - kt) * 5)) * Math.exp(-(t - kt) * 2.5), tip[2]); popOne.rotation.set(0.3, (t - kt) * 2, 0); }
  cracks.forEach((m, k) => { const q = ss(12.8 + (k >> 1) * 0.05, 14.2, t); m.visible = q > 0.01 && t < T_ERUPT + 0.8; m.scale.set(q, 1, q); });
  // Mike's house
  const mh = houseAt(t); HL.outer.visible = !!mh; HL.outer.rotation.order = 'YXZ'; if (mh) { HL.outer.position.copy(SL(mh.s || 0, mh.l || 0, mh.y)); HL.outer.rotation.set(mh.rx || 0, YAW, mh.rz || 0); const q = mh.sq || 1, z = t > 30.85 && t < 31 ? 0.01 : mh.sc || 1; HL.outer.scale.set(z / Math.sqrt(q), z * q, z / Math.sqrt(q)); } HL.mh = !!mh; deck.visible = t >= 20.8 && t < T_BURP; deck.position.set(0, t < 21.45 && mh ? mh.y - 0.2 : VH + 0.8, 0);
  houses.forEach((h, k) => { h.boards.visible = h.eyes.visible = false; h.smoke.forEach((sm, j) => { const ph = (t * 0.45 + j / 3 + k * 0.17) % 1; sm.visible = k !== D.mikeH && !(k < INNER && t > 35) || k === D.mikeH && (t > 21.5 && t < T_BURP) || k === D.mikeH && t > T_HOME; sm.position.set(h.chimney.x + Math.sin(ph * 6 + k) * 0.6, h.chimney.y + 1.8 + ph * 5, h.chimney.z); sm.scale.setScalar(0.6 + ph * 1.2); sm.material.opacity = 0.6 * (1 - ph); }); });
  const hb = houses[5]; hb.g.children[3].visible = hb.g.children[4].visible = !(t > 45.2); hb.g.position.z = t > 44.25 && t < 44.6 ? Math.sin((t - 44.25) * 70) * 0.25 * (1 - (t - 44.25) / 0.35) : 0;
  // door
  door.visible = (t > 45.2 && t < 51); wave.visible = t >= 46.4 && t < 51; if (door.visible) { if (t < 46.4) { const d = doorAt(t); door.position.set(...d.p); const ang = Math.atan2(-DB[1], DB[0]); door.rotation.order = 'YZX'; door.rotation.set(0, ang, (1 - d.k) * Math.PI / 2); } else { const q = surf(t), q2 = surf(t + 0.05); door.position.set(q.s, q.y - 0.05, q.l); door.rotation.order = 'YZX'; const hd = Math.atan2(-(q2.l - q.l), q2.s - q.s); door.rotation.set(Math.sin(t * 5) * 0.1, hd - q.spin, q.jy > 0 ? 0.25 * Math.cos((t - 49) / 0.95 * Math.PI) : clamp(Math.atan2(q2.y - q.y, Math.hypot(q2.s - q.s, q2.l - q.l)), -1, 1) * 0.9); wave.position.set(q.s, Math.max(0, q.y - q.jy - LAVA_Y - 0.35) + LAVA_Y - 0.6, q.l); wave.rotation.set(0, hd, 0); wave.scale.setScalar((q.r < 20 ? 0.62 + q.r * 0.012 : 0.85) * (1 + 0.04 * Math.sin(t * 9))); } }
  // fishing
  const fs = t >= 40.4 && t < T_FEED; rod.visible = fline.visible = fs; boot.visible = t > 54.2 && t < T_FEED; if (fs) { const [s, l] = ROOF[2]; const pull = ss(54.12, 54.45, t); const a = [s + 0.9, RIDGE + 1.6, l + 3.4], b = [s + lerp(1.0, 4.3, pull), RIDGE + lerp(3.2, 6.6, pull) + Math.sin(t * 2) * 0.12, l + lerp(9.4, 5.4, pull)]; link(rod, a, b); const c = [b[0] + Math.sin(t * 3) * 0.2, lerp(LAVA_Y, RIDGE + 1.9, pull) + 1.2, b[2] + lerp(0.2, 0.4, pull)]; link(fline, b, c); boot.position.set(c[0], c[1] - 1.2, c[2]); boot.rotation.set(0, 0.3 + Math.sin(t * 2) * 0.25, Math.sin(t * 5) * 0.2); boot.scale.setScalar(0.95); }
  // catapult + food
  cat.visible = t >= T_FEED && t < 78; catArm.rotation.x = -catAng(t); catArm.rotation.x = catAng(t);
  const ride = (m, k, t0) => { m.visible = t >= t0 && t < LAUNCH[k][0] + FLY; if (!m.visible) return; const q = itemAt(k, t); m.position.set(...q); const a = Math.max(0, t - LAUNCH[k][0]); m.rotation.set(a * 7, a * 3, 0); }; ride(chair, 0, T_FEED); ride(turnip, 1, 58.5); ride(sack, 3, 62.7); if (sack.visible && t < T_CORN) sack.position.y -= 0.9;
  cobs.forEach((c, j) => { const on = t >= 62.7 && t < 76; c.visible = on; if (!on) return; if (j < 8) { const a = t - T_CORN - 0.1 - j * 0.03; if (t < T_CORN + 0.1) { c.visible = false; return; } const q = arc(REL, [Math.cos(j * 2.1) * 3, VH - 1, Math.sin(j * 2.1) * 3], FLY + 0.15 + j * 0.03, 95 + j * 3, a); c.visible = a > 0 && a < FLY + 0.15 + j * 0.03; c.position.set(...q); c.rotation.set(a * 9 + j, j, a * 6); } else { c.position.set(-6 - (j % 3) * 1.6, 0.6, 73 + (j % 2) * 1.6 + (j > 11 ? 1 : 0)); c.rotation.set(Math.PI / 2, 0, j * 1.3); } });
  // burp ring
  ring.visible = false; for (const [tb, s0] of [[T_BURP, 1], [T_SPIT, 0.7]]) { const a = t - tb; if (a > 0 && a < 1.7) { ring.visible = true; ring.position.set(0, VH + 3 + a * 13, 0); const s = s0 * (4 + a * 8); ring.scale.set(s, s, s); ring.material.opacity = 0.95 * (1 - a / 1.7); } }
  // popcorn
  if (t >= T_POP) { popI.visible = true; let m = 0; POPS.forEach((p, j) => { const a = t - p.t0; if (a < 0) { _o.scale.setScalar(0); _o.position.set(0, -50, 0); } else { const land = a >= p.T; const q = land ? [p.s, p.y, p.l] : arc([0, VH, 0], [p.s, p.y, p.l], p.T, 32, a); const b = land ? a - p.T : 0; _o.position.copy(SL(q[0], q[2], q[1] + (land && b < 0.5 ? Math.abs(Math.sin(b * 9)) * 1.2 * (1 - b * 2) : 0))); _o.rotation.set(p.r[0] + (land ? 0 : (p.T - a) * 5), p.r[1], p.r[2] + (land ? 0 : (p.T - a) * 3)); let s = p.k * Math.min(1, 0.35 + a * 1.5); if (campT && Math.hypot(p.s, p.l - 72) < 13) s = 0; if (p.out && t > 80 && Math.abs(p.s) < 14 && p.l > 64) s = 0; _o.scale.setScalar(s); } _o.updateMatrix(); popI.setMatrixAt(m++, _o.matrix); }); popI.userData.n = m; } else { popI.visible = false; popI.userData.n = POPS.length; }
  popI.userData.hold = (p, s) => { const q = popI.userData.n; if (q >= POPS.length + 80) return; _o.position.copy(p); _o.rotation.set(q, q * 2, 0); _o.scale.setScalar(s); _o.updateMatrix(); popI.setMatrixAt(popI.userData.n++, _o.matrix); };
  // particles
  let ci = 0, di = 0; BURSTS.forEach(([t0, p0, n, v, up, size, cols, life, lav], bi) => { const a = t - t0; if (a < 0 || a > life) return; const p = SL(p0[0], p0[2], p0[1]); for (let j = 0; j < n; j++) { if ((lav ? di : ci) >= CRN) break; const h1 = HR[(j * 3 + bi * 97) % 3999], h2 = HR[(j * 3 + 1 + bi * 97) % 3999], an = HR[(j * 3 + 2 + bi * 97) % 3999] * 6.283; const r = v * (0.1 + 1.2 * h1) * a, y = p.y + up * (0.2 + 1.1 * h2) * a - 17 * a * a; _o.position.set(p.x + Math.cos(an) * r, Math.max(0.2, y), p.z + Math.sin(an) * r); _o.rotation.set(a * 8 + j, a * 6, 0); _o.scale.setScalar(size * (0.6 + h2 * 0.8) * (a > life - 0.25 ? (life - a) / 0.25 : 1)); _o.updateMatrix(); const M = lav ? dropI : crumbI, q = lav ? di++ : ci++; M.setMatrixAt(q, _o.matrix); M.setColorAt(q, cols[j % cols.length]); } });
  const drop = (s, y, l, r, j) => { if (di >= CRN) return; _o.position.copy(SL(s, l, y)); _o.rotation.set(0, 0, 0); _o.scale.setScalar(r); _o.updateMatrix(); dropI.setMatrixAt(di, _o.matrix); dropI.setColorAt(di++, LCOL[j % 4]); };
  if (hot > 0.3) for (let j = 0; j < 22; j++) { const ph = (t * 0.9 + HR[j]) % 1, a = HR[j + 50 + Math.floor(t * 0.9 + HR[j]) * 7 % 900] * 6.283; drop(Math.cos(a) * (2 + ph * 9), VH + 22 * ph * (1.1 - ph), Math.sin(a) * (2 + ph * 9), 0.6 * (1 - ph * 0.5), j); }
  if (t >= 46.4 && t < 51) { const q = surf(t); if (q.jy < 0.4) for (let j = 0; j < 46; j++) { const ph = (t * 2.2 + HR[j + 200]) % 1; const sd = j % 2 ? 1 : -1; const b = surf(t - ph * 0.45); drop(b.s - 2 + HR[j + 300] * 2, b.y - b.jy + 7.5 * HR[j + 400] * ph * (1.25 - ph) * 2, b.l + sd * (1.6 + ph * 4.2 * HR[j + 500] * 1.6), 0.42 * (1 - ph * 0.6), j); } }
  if (poolR(t) > 30 && t < 71) for (let j = 0; j < 26; j++) { const q = t * 0.8 + HR[j + 600], ph = q % 1, e = Math.floor(q) * 13 + j * 7; const a = HR[(e + 700) % 3999] * 6.283, r = 25 + (poolR(t) * 0.85 - 25) * HR[(e + 1700) % 3999]; drop(Math.cos(a) * r, LAVA_Y - 0.3 + 4 * ph * (0.7 - ph) * 3, Math.sin(a) * r, 0.7 * (1 - ph * 0.5), j); }
  for (const [M, n] of [[crumbI, ci], [dropI, di]]) { for (let j = n; j < CRN; j++) M.setMatrixAt(j, ZERO_M); M.instanceMatrix.needsUpdate = true; M.instanceColor.needsUpdate = true; }
  let pi = 0; const puff = (s, y, l, r, o, col = '#e8d4b0') => { if (pi >= puffs.length || r <= 0) return; const m = puffs[pi++]; m.visible = true; m.position.copy(SL(s, l, y)); m.scale.setScalar(r); m.material.opacity = o; m.material.color.set(col); };
  PUFFS.forEach(([t0, p, n, r, s, col]) => { const a = t - t0; if (a < 0 || a > 1.5) return; for (let j = 0; j < n; j++) { const an = j / n * 6.283 + 0.3, d = r * (0.4 + (1 - Math.exp(-a * 3.2)) * (0.8 + (j % 3) * 0.2)); puff(p[0] + Math.cos(an) * d, p[1] + 0.8 + a * (1.5 + j % 3) * 1.5, p[2] + Math.sin(an) * d, s * (0.5 + a * 0.6) * (1 - ss(0.9, 1.5, a)), 0.9 * (1 - a / 1.5), col); } });
  if (t > 16 && !(t > 20.8 && t < T_BURP) && t < 80) for (let j = 0; j < 13; j++) { const ph = (t * 0.35 + j / 13) % 1; puff(Math.sin(j * 2.3 + t * 0.5) * (1.5 + ph * 5) + ph * 6, VH + 1 + ph * 19, Math.cos(j * 1.7) * (1 + ph * 3) - ph * 5, 1.6 + ph * 3.6, 0.95 * (1 - ph * ph), t > T_POP ? '#fff8ea' : '#8c7f7c'); }
  if (t > 24 && t < T_BURP) for (let j = 0; j < 12; j++) { const a = j / 12 * 6.283, ph = (t * 0.9 + j * 0.37) % 1; puff(Math.cos(a) * (7.5 + ph * 2), VH + 0.5 + ph * 5, Math.sin(a) * (7.5 + ph * 2), 0.6 + ph * 0.9, 0.7 * (1 - ph), '#f2ece4'); }
  if (t > 12.9 && t < T_ERUPT) for (let j = 0; j < 16; j++) { const a = j * 2.4, ph = (t * 1.3 + j * 0.21) % 1; puff(Math.cos(a) * (6 + j % 5 * 1.8), ph * 5, Math.sin(a) * (5 + j % 4 * 1.8), 0.4 + ph * 0.7, 0.75 * (1 - ph), '#f4ead4'); }
  if (mh && t > T_BURP && t < 29.6) for (let j = 0; j < 16; j++) { const b = houseAt(Math.max(T_BURP, t - j * 0.045)); puff(b.s || 0, b.y - 3, b.l || 0, 1.4 + j * 0.22, 0.8 * (1 - j / 16), '#d8d0c8'); }
  // villagers
  let si = 0, fi = 0; const star = (p, s = 1.1) => { if (si >= stars.length) return; const m = stars[si++]; m.visible = true; m.position.copy(p); m.scale.setScalar(s); };
  const flame = (p, s, j = 0) => { if (fi >= 40) return; const a = fl1[fi], b = fl2[fi++]; a.visible = b.visible = true; a.position.copy(p); a.scale.set(s, s * (1 + 0.25 * Math.sin(t * 23 + j)), s); b.position.copy(p); b.position.add(A.clone().multiplyScalar(0.35 * s)); b.position.y -= 0.35 * s; b.scale.copy(a.scale); };
  if (mh && t > 30.7 && t < 31) star(SL(mh.s, mh.l, mh.y), 60 * Math.sin((t - 30.7) / 0.3 * Math.PI) + 0.1);
  if (boot.visible) { const b = boot.position; for (let j = 0; j < 5; j++) flame(SL(b.x + [0, 0.8, 1.6, -0.5, 0.5][j], b.z, b.y + [2.2, 0.9, 0.5, 1.4, 2.6][j]), 0.6, j); }
  if (t > 37.5 && t < 56) [3, 4, 5, 8, 9, 11].forEach((hk, j) => { const [s, l] = HSL[hk], r = Math.hypot(s, l); const x = (j % 2 ? 1 : -1) * 4.6; flame(SL(s - l / r * x - s / r * 4.8, l + s / r * x - l / r * 4.8, 3 + 0.3 * Math.sin(t * 9 + j)), 1.4, j); });
  for (let i = 0; i < N; i++) {
    const v = V[i], o = state(i, t); v.o = o; const p = SL(o.s, o.l, o.y); v.root.visible = o.vis !== false; if (!v.root.visible) { v.eatP = null; continue; } v.root.rotation.order = 'YXZ'; v.root.position.copy(p); v.root.rotation.set(0, Math.PI / 2 - o.h, 0);
    if (o.roll) { v.root.rotation.x = o.roll; v.root.position.y += 1.2 * Math.abs(Math.sin(o.roll / 2)); } if (o.roll2) { v.root.rotation.x = o.roll2; v.root.position.y += 3 * Math.sin(o.roll2 / 2); }
    const sq = 1 - 0.25 * (o.squash || 0); v.root.scale.set(1.0 / Math.sqrt(sq), sq, 1.0 / Math.sqrt(sq)); if (o.splat) v.root.scale.z = 0.45;
    const mv = o.sp > 1, ph = o.w, sit = o.sit, fat = o.fat || 0;
    v.body.position.y = (mv ? Math.abs(Math.sin(ph)) * 0.5 : Math.sin(t * 2.2 + v.seed) * 0.04) - (sit ? 0.6 : 0); v.body.rotation.set(0, 0, 0); const tor = v.body.children[0]; tor.scale.set(1 + fat * 0.45, 1.05 + fat * 0.12, 0.95 + fat * 0.6); v.body.children[1].scale.set(1 + fat * 0.45, 1 + fat * 0.6, 1);
    v.skinMat.color.copy(v.skin0).lerp(C('#57494a'), o.soot * 0.9); v.tunicMat.color.copy(v.tunic0).lerp(C('#3a3436'), o.soot * 0.8);
    const [aL, aR] = v.arms; aL.rotation.set(0, 0, 0); aR.rotation.set(0, 0, 0); aL.position.x = -1.1 - fat * 0.35; aR.position.x = 1.1 + fat * 0.35; let hx = -0.32 - (o.look || 0) * 0.5, hz = 0;
    switch (o.pose) {
      case 'look': aL.rotation.x = -0.4; aR.rotation.set(-2.3, 0, 0.5); break;
      case 'up': case 'panic': aL.rotation.z = -2.5 + Math.sin(t * 28 + i) * 0.35; aR.rotation.z = 2.5 + Math.sin(t * 28 + i + 1) * 0.35; break;
      case 'cheer': aL.rotation.z = -2.6 + Math.sin(t * 14 + i) * 0.3; aR.rotation.z = 2.6 - Math.sin(t * 14 + i) * 0.3; break;
      case 'wave': aR.rotation.z = 2.6 + Math.sin(t * 13) * 0.45; break;
      case 'point': aL.rotation.set(-1.45 + Math.sin(t * 9) * 0.12, 0, 0.35); hz = 0.1 * Math.sin(t * 6); break;
      case 'munch': { const k = Math.sin(t * 17 + v.seed); aL.rotation.set(-1.7 - k * 0.35, 0, 0.5); aR.rotation.set(-1.7 + k * 0.35, 0, -0.5); v.body.rotation.x = 0.08; break; }
      case 'push': case 'hold': aL.rotation.x = aR.rotation.x = -1.5; v.body.rotation.x = o.pose === 'push' ? 0.22 : 0; break;
      case 'hold1': aR.rotation.set(-1.25, 0, 0); aL.rotation.set(-1.35, 0, 0.35); break;
      case 'surf': aL.rotation.z = -1.45 + Math.sin(t * 6) * 0.25; aR.rotation.z = 1.45 + Math.sin(t * 6) * 0.25; v.body.rotation.z = Math.sin(t * 5) * 0.12; v.body.position.y -= 0.35; break;
      case 'land': aL.rotation.z = -1.2; aR.rotation.z = 1.2; break;
      case 'farm': { const w = Math.sin(t * 4 + v.seed); aR.rotation.x = -0.7 - w * 0.6; aL.rotation.x = -0.4 - w * 0.4; v.body.rotation.x = 0.25 + w * 0.1; break; }
      case 'flat': aL.rotation.z = -2.2; aR.rotation.z = 2.2; break;
      default: if (mv) { aL.rotation.x = Math.sin(ph) * 0.8; aR.rotation.x = -Math.sin(ph) * 0.8; }
    }
    if (o.lean) v.body.rotation.x += o.lean;
    if (v.tool) v.tool.visible = o.pose === 'farm'; if (i === BOBI) beard.visible = t < 14.35 || t >= 80.1; if (i === TIMI) shades.visible = !!o.shades;
    v.feet.forEach((ft, s) => { const lf = mv ? Math.max(0, Math.sin(ph + s * Math.PI)) * 0.6 : o.foot ? Math.max(0, Math.sin(t * 22 + s * Math.PI)) * 1 : 0; ft.position.y = 0.3 + lf + (sit ? 0.15 : 0); ft.position.z = 0.1 + (mv ? Math.sin(ph + s * Math.PI) * 0.45 : 0) + (sit ? 0.9 : 0); ft.position.x = (s ? 1 : -1) * (o.pose === 'surf' ? 0.85 : 0.55); });
    let fk = o.fk; if (!fk) fk = ((t + v.seed * 3) % 9 < 1.5 && !mv) ? 'happy' : ((t + v.blink) % 3.7 < 0.13 ? 'blink' : 'calm'); if (v.faceMat.map !== FACES[fk]) { v.faceMat.map = FACES[fk]; v.faceMat.needsUpdate = true; }
    v.head.rotation.set(hx, 0, hz);
    if (o.bub && o.bt > 0) { v.bub.visible = true; if (v.bub.material.map !== BUB[o.bub]) { v.bub.material.map = BUB[o.bub]; v.bub.material.needsUpdate = true; } const s = 2.6 * backOut(o.bt / 0.25); v.bub.scale.set(s, s, 1); v.bub.position.set(0.8, 7.3, 0); } else v.bub.visible = false;
    v.eatP = o.eat ? p.clone().add(V3(Math.cos(o.h), 0, Math.sin(o.h)).multiplyScalar(2.0)).setY(o.y + 2.6) : null;
    if (o.stars) for (let j = 0; j < 3; j++) { const a = t * 4 + j * 2.09; star(V3(p.x + Math.cos(a) * 1.8, o.y + (sit ? 5.2 : 5.9), p.z + Math.sin(a) * 1.8)); }
    if (o.smoke) for (let j = 0; j < 4; j++) { const q = (t * 1.1 + j / 4) % 1; puff(o.s + Math.sin(q * 7 + j) * 0.4, o.y + 5 + q * 3.4, o.l, 0.35 + q * 0.6, 0.7 * (1 - q), '#6a6462'); }
    if (o.butt) { for (let j = 0; j < 3; j++) flame(SL(o.s + (j - 1) * 0.7, o.l - 0.2, o.y - 0.4), 1.0, j); for (let j = 0; j < 10; j++) puff(o.s - j * 0.18, o.y - 2 - j * 1.8, o.l, 0.9 + j * 0.12, 0.7 * (1 - j / 10), '#6a6462'); if (fl1[fi - 1]) for (let j = fi - 3; j < fi; j++) { fl1[j].rotation.x = fl2[j].rotation.x = Math.PI; } } else if (i === N - 1) for (let j = 0; j < fi; j++) if (!(t > 41.85 && t < 43.3)) fl1[j].rotation.x = fl2[j].rotation.x = 0;
  }
  if (t > 41.15 && t < 41.85) { flame(SL(SX[0] - 1.6, SX[2] - 0.5, 2.6), 0.7, 1); flame(SL(SX[0] + 1.6, SX[2] - 0.5, 2.6), 0.7, 2); }
  for (let j = pi; j < puffs.length; j++) puffs[j].visible = false; for (let j = si; j < stars.length; j++) stars[j].visible = false; for (let j = fi; j < 40; j++) fl1[j].visible = fl2[j].visible = false;
}
function hideOccluders(t, st) {
  const dirty = new Set(), TR = window.TREEINST; TR.forEach(T => { if (T.hidden) { T.parts.forEach(([m, i, mx]) => { m.setMatrixAt(i, mx); dirty.add(m); }); T.hidden = false; } }); houses.forEach((h, k) => h.outer.visible = k === D.mikeH ? HL.mh : true);
  const flush = () => dirty.forEach(m => m.instanceMatrix.needsUpdate = true); const n = shotN(t); if (n === 3) return flush();
  const cp = camera.position.clone(), dir = V3(); camera.getWorldDirection(dir); const FD = cp.distanceTo(FOCUS), tf = Math.tan(camera.fov * Math.PI / 360);
  const blocks = (p, r, frac) => { const v = p.clone().sub(cp), al = v.dot(dir); if (al < -r || al > FD * frac) return false; return v.sub(dir.clone().multiplyScalar(al)).length() < Math.max(4, al * tf * 0.95) + r; };
  const keepH = { 18: [2, 3], 19: [3, 4], 20: [0, 1, 2], 21: [3, 4], 22: [5, 6], 25: [2], 26: [2] }[n] || []; const far = [9, 15, 34, 36].includes(n);
  houses.forEach((h, k) => { if (k === D.mikeH || keepH.includes(k)) return; if (far ? h.base.distanceTo(cp) < 26 : blocks(h.base.clone().setY(4), 6, 0.86)) h.outer.visible = false; });
  TR.forEach(T => { const p = V3(T.x, 6, T.z); if ((!far && blocks(p, 3, 0.95)) || Math.hypot(T.x - cp.x, T.z - cp.z) < 26) { T.parts.forEach(([m, i]) => { m.setMatrixAt(i, ZERO_M); dirty.add(m); }); T.hidden = true; } });
  const keep = { 11: [BOBI, TIMI] }[n] || SPECIAL; V.forEach((v, i) => { if (keep.includes(i) || !v.root.visible) return; const p = v.root.position.clone().setY(v.root.position.y + 3); if (p.distanceTo(cp) < (far ? 16 : n === 35 || n === 29 || n === 30 ? 29 : 14)) { v.root.visible = false; return; } if (![15, 17, 18, 19, 21, 39, 32, 34, 36, 27, 35, 37].includes(n)) { const q = p.sub(cp), al = q.dot(dir); if (al > 0 && al < FD * 0.86 && q.sub(dir.clone().multiplyScalar(al)).length() < 3 + al * tf * 0.7) v.root.visible = false; } });
  if (n === 11 || n === 14 || n === 17) { V[BOBI].root.visible = V[TIMI].root.visible = n === 17 ? false : V[BOBI].root.visible && false; }
  V.forEach(v => { if (v.eatP && v.root.visible) popI.userData.hold(v.eatP, 0.95); v.eatP = null; }); for (let j = popI.userData.n; j < POPS.length + 80; j++) popI.setMatrixAt(j, ZERO_M); popI.instanceMatrix.needsUpdate = true;
  flush();
}
window.renderFrame = (f) => {
  const t = f / FPS, st = simTime(t); if (t >= COLD && t < CARD) { drawOverlay(t); return out.toDataURL('image/jpeg', 0.92); }
  update(st, t); shot(t, st); hideOccluders(t, st);
  if (shakeAmt > 0.02) { camera.position.x += Math.sin(t * 71) * shakeAmt; camera.position.y += Math.sin(t * 53) * shakeAmt; }
  renderer.render(scene, camera); octx.drawImage(renderer.domElement, 0, 0); drawOverlay(t); return out.toDataURL('image/jpeg', 0.92);
};
window.READY = true;
// debug: ids of crowd / houses in view, to catch things popping mid-shot (run over all frames)
window.visSet = (f) => { const t = f / FPS, st = simTime(t); update(st, t); shot(t, st); hideOccluders(t, st); camera.updateMatrixWorld(); const fr = new THREE.Frustum(); fr.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); const sp = (p, r) => fr.intersectsSphere(new THREE.Sphere(p, r)); const o = { shot: shotN(t), v: {} }; V.forEach((v, i) => { if (!SPECIAL.includes(i) && sp(v.root.position.clone().setY(v.root.position.y + 3), 1.5)) o.v['v' + i] = v.root.visible; }); houses.forEach((h, i) => { if (i !== D.mikeH && sp(h.base, 5)) o.v['h' + i] = h.outer.visible; }); window.TREEINST.forEach((T, i) => { if (sp(V3(T.x, 5, T.z), 3)) o.v['t' + i] = !T.hidden; }); return o; };
