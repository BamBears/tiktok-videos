import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const SW = 1080, SH = 1920, FPS = 30;
const D = await (await fetch('sim.json')).json();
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
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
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
  trees.forEach((tp, i) => {
    const [x, z] = P(...tp);
    const s = R(0.9, 1.35);
    o.position.set(x, 1.6 * s, z); o.rotation.set(0, R(0, 3), 0); o.scale.set(s, s, s); o.updateMatrix(); trunk.setMatrixAt(i, o.matrix);
    if (rnd() < 0.55) {
      for (let k = 0; k < 3; k++) {
        o.position.set(x + R(-1, 1) * s, (4.6 + k * 1.3) * s, z + R(-1, 1) * s);
        o.scale.setScalar((3.2 - k * 0.55) * s); o.rotation.set(R(0, 3), R(0, 3), 0); o.updateMatrix();
        blob.setMatrixAt(bi, o.matrix); blob.setColorAt(bi, greens[(i + k) % 4]); bi++;
      }
    } else {
      for (let k = 0; k < 3; k++) {
        o.position.set(x, (4.4 + k * 2.1) * s, z);
        o.scale.set((3.4 - k * 0.9) * s, 3.4 * s, (3.4 - k * 0.9) * s); o.rotation.set(0, R(0, 3), 0); o.updateMatrix();
        cone.setMatrixAt(ci, o.matrix); cone.setColorAt(ci, greens[(i + k + 2) % 4]); ci++;
      }
    }
  });
  blob.count = bi; cone.count = ci;
  for (const m of [trunk, blob, cone]) { m.castShadow = true; scene.add(m); }
}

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
const N = D.frames[0].length - 2;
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

// ---------- pipette ----------
const pip = new THREE.Group(); scene.add(pip);
{
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.3, 11, 20, 1, true), new THREE.MeshToonMaterial({ color: '#d8f2ff', transparent: true, opacity: 0.35, gradientMap: grad, side: THREE.DoubleSide, depthWrite: false }));
  glass.position.y = 8.5; pip.add(glass);
  const tip = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 0.25, 3.2, 20, 1, true), glass.material); tip.position.y = 1.6; pip.add(tip);
  const liq = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 6, 16), new THREE.MeshBasicMaterial({ color: '#6dff3a' })); liq.position.y = 6.2; pip.add(liq);
  const liq2 = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 0.2, 3.0, 16), liq.material); liq2.position.y = 1.7; pip.add(liq2);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(2.0, 20, 14), toon('#e8404c')); bulb.scale.set(1, 1.6, 1); bulb.position.y = 16.5; pip.add(bulb);
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 1.7, 0.8, 20), toon('#b8303c')); ring.position.y = 14; pip.add(ring);
  pip.userData.bulb = bulb;
}
const drop = new THREE.Mesh(new THREE.SphereGeometry(0.7, 14, 10), new THREE.MeshBasicMaterial({ color: '#7dff4a' })); drop.scale.set(1, 1.3, 1); scene.add(drop);
const splash = new THREE.Mesh(new THREE.TorusGeometry(1, 0.15, 6, 32), new THREE.MeshBasicMaterial({ color: '#7dff4a', transparent: true })); splash.rotation.x = Math.PI / 2; scene.add(splash);

// ---------- effect pools ----------
const puffs = [];
for (let i = 0; i < 160; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({ color: '#8cf060', transparent: true, depthWrite: false })); m.visible = false; scene.add(m); puffs.push(m); }
const words = [];
for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PLUS1, depthTest: false, transparent: true })); s.renderOrder = 11; s.visible = false; scene.add(s); words.push(s); }

// ---------- camera path ----------
const PZ = D.pz;
const pzPos = P(D.frames[Math.round(D.t_drop * FPS)][PZ][0], D.frames[Math.round(D.t_drop * FPS)][PZ][1]);
const pzH = D.frames[Math.round(D.t_drop * FPS)][PZ][3];
const pzYaw = Math.atan2(Math.cos(pzH), Math.sin(pzH)) * 180 / Math.PI;
const hideEv = D.events.find(e => e[1] === 'hide' && e[0] > 19.8) || D.events.find(e => e[1] === 'hide');
const hidePos = P(hideEv[2], hideEv[3]);
const hideYaw = Math.atan2(-hidePos[0], -hidePos[1]) * 180 / Math.PI;
// zombie centroid track (smoothed)
const zc = []; { let cx = pzPos[0], cz = pzPos[1];
  for (let f = 0; f < D.nf; f++) { const fr = D.frames[f]; let sx = 0, sz = 0, n = 0;
    for (let i = 0; i < N; i++) if (fr[i][2] === 1 || fr[i][2] === 2) { const p = P(fr[i][0], fr[i][1]); sx += p[0]; sz += p[1]; n++; }
    if (n) { cx = lerp(cx, sx / n, 0.04); cz = lerp(cz, sz / n, 0.04); } zc.push([cx, cz]); } }
const nightYaw = Math.atan2(-P(700, 2250)[0], -P(700, 2250)[1]) * 180 / Math.PI;
// keys: t, target(x,z), dist, pitch(deg), yaw(deg)
function camKeys(f) {
  const z = zc[f];
  return [
    [0.0, [0, 0], 600, 64, -20],
    [3.9, [0, 4], 260, 52, 8],
    [4.6, [pzPos[0] - 4, pzPos[1] - 2], 64, 44, pzYaw - 25],
    [9.3, [pzPos[0], pzPos[1]], 54, 48, pzYaw - 8],
    [11.6, [pzPos[0], pzPos[1]], 36, 50, pzYaw],
    [13.8, [pzPos[0], pzPos[1]], 25, 44, pzYaw + 6],
    [14.6, [pzPos[0], pzPos[1]], 27, 46, pzYaw + 6],
    [16.3, [z[0], z[1]], 140, 55, 30],
    [19.2, [z[0], z[1]], 185, 58, 20],
    [19.9, [hidePos[0], hidePos[1]], 62, 48, hideYaw - 12],
    [22.6, [hidePos[0], hidePos[1]], 54, 48, hideYaw + 8],
    [24.3, P(780, 2080), 140, 54, nightYaw - 20],
    [28.0, P(700, 2180), 120, 56, nightYaw + 5],
    [31.5, P(700, 2250), 150, 60, nightYaw + 15],
  ];
}
function cameraAt(t, f) {
  const K = camKeys(f);
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[i], b = K[i + 1];
  const k = ss(a[0], b[0], t);
  const tx = lerp(a[1][0], b[1][0], k), tz = lerp(a[1][1], b[1][1], k);
  // log-interp distance for smooth zoom
  const dist = Math.exp(lerp(Math.log(a[2]), Math.log(b[2]), k));
  const pitch = lerp(a[3], b[3], k) * Math.PI / 180, yaw = lerp(a[4], b[4], k) * Math.PI / 180;
  const h = Math.sin(pitch) * dist, r = Math.cos(pitch) * dist;
  camera.position.set(tx + Math.sin(yaw) * r, h + 2, tz + Math.cos(yaw) * r);
  camera.lookAt(tx, 2, tz);
}

// ---------- overlay ----------
const CAP = [
  [0.25, 4.0, [['WHAT IF A', '#ffffff', 74], ['ZOMBIE VIRUS', '#8ff05a', 118], ['BROKE OUT HERE?', '#ffffff', 74]]],
  [4.3, 9.75, [['150 tiny villagers', '#ffffff', 84], ['living in peace', '#ffd84a', 84]]],
  [9.85, 12.4, [["Let's add", '#ffffff', 84], ['ONE DROP.', '#8ff05a', 120]]],
  [12.5, 14.9, [['PATIENT', '#ffffff', 96], ['ZERO', '#ff5a4a', 140]]],
  [15.1, 19.5, [['It starts', '#ffffff', 84], ['SPREADING', '#ff5a4a', 124]]],
  [19.6, 23.7, [['Some run...', '#ffffff', 84], ['some HIDE', '#ffd84a', 116]]],
  [24.4, 28.0, [['By nightfall...', '#c4b4ff', 92], ['almost GONE', '#ff5a4a', 120]]],
];
function txt(s, x, y, size, col, a = 1, lw = null) {
  octx.save(); octx.globalAlpha = a;
  octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round';
  octx.lineWidth = lw ?? size * 0.17; octx.strokeStyle = '#22161e'; octx.strokeText(s, x, y);
  octx.fillStyle = col; octx.fillText(s, x, y); octx.restore();
}
function shadowTxt(s, x, y, size, col) { octx.save(); octx.globalAlpha = 0.35; octx.font = `${size}px Lilita`; octx.textAlign = 'center'; octx.textBaseline = 'middle'; octx.lineJoin = 'round'; octx.lineWidth = size * 0.17; octx.strokeStyle = '#000'; octx.strokeText(s, x + 4, y + 8); octx.fillStyle = '#000'; octx.fillText(s, x + 4, y + 8); octx.restore(); txt(s, x, y, size, col); }
function rr(x, y, w, h, r) { octx.beginPath(); octx.roundRect(x, y, w, h, r); }
let prevCounts = null; const changeT = { h: -9, i: -9 };
function counts(fr) { let h = 0, inf = 0; for (let i = 0; i < N; i++) { const s = fr[i][2]; if (s === 0 || s === 3) h++; else inf++; } return [h, inf]; }
const CHANGES = { h: [], i: [] };
{ let p = null; for (let f = 0; f < D.nf; f++) { const c = counts(D.frames[f]); if (p) { if (c[0] !== p[0]) CHANGES.h.push(f / FPS); if (c[1] !== p[1]) CHANGES.i.push(f / FPS); } p = c; } }
const since = (arr, t) => { let b = -9; for (const x of arr) if (x <= t) b = x; return t - b; };
function pill(x, y, w, h, col, label, val, pop, icon) {
  octx.save(); octx.translate(x + w / 2, y + h / 2); const s = 1 + 0.14 * Math.max(0, 1 - pop / 0.25); octx.scale(s, s);
  octx.fillStyle = 'rgba(0,0,0,0.4)'; rr(-w / 2, -h / 2 + 7, w, h, h / 2); octx.fill();
  octx.fillStyle = '#1e1e30'; octx.strokeStyle = col; octx.lineWidth = 6; rr(-w / 2, -h / 2, w, h, h / 2); octx.fill(); octx.stroke();
  const ix = -w / 2 + h / 2 + 2; octx.fillStyle = col; octx.strokeStyle = '#22161e'; octx.lineWidth = 4; octx.beginPath(); octx.arc(ix, 0, h / 2 - 12, 0, 7); octx.fill(); octx.stroke();
  octx.fillStyle = '#fff';
  if (icon === 'heart') { octx.beginPath(); octx.moveTo(ix, 14); octx.bezierCurveTo(ix - 26, -4, ix - 12, -24, ix, -10); octx.bezierCurveTo(ix + 12, -24, ix + 26, -4, ix, 14); octx.fill(); }
  else { octx.beginPath(); octx.arc(ix, 0, 9, 0, 7); octx.fill(); for (let j = 0; j < 6; j++) { const a = j / 6 * Math.PI * 2; octx.beginPath(); octx.arc(ix + Math.cos(a) * 15, Math.sin(a) * 15, 4, 0, 7); octx.fill(); } }
  txt(label, ix + h / 2 + 62, -22, 28, '#c8c8dc', 1, 5);
  txt(String(val), ix + h / 2 + 62, 18, 56, '#ffffff', 1, 8);
  octx.restore();
}
function drawOverlay(t, f) {
  const fr = D.frames[f];
  const T_END = 28.1;
  if (t >= T_END) {
    const k = ss(T_END, T_END + 0.5, t);
    octx.save(); octx.filter = `blur(${(k * 14).toFixed(1)}px)`; octx.drawImage(renderer.domElement, 0, 0); octx.restore();
    octx.fillStyle = `rgba(8,6,22,${0.58 * k})`; octx.fillRect(0, 0, SW, SH);
    const a = t - T_END;
    const pop = (s, y, size, col, d) => { const kk = (a - d) / 0.3; if (kk <= 0) return; octx.save(); octx.translate(SW / 2, y); const sc = backOut(kk); octx.scale(sc, sc); shadowTxt(s, 0, 0, size, col); octx.restore(); };
    pop('WILL THEY', 880, 110, '#ffffff', 0.2);
    pop('SURVIVE?', 1010, 150, '#ffd84a', 0.4);
    return;
  }
  // captions (smaller subtitles)
  for (const [t0, t1, lines] of CAP) {
    if (t < t0 || t >= t1) continue;
    const ys = lines.length === 3 ? [300, 365, 430] : [320, 395];
    lines.forEach(([s, col, size], j) => {
      const k = (t - t0 - j * 0.14) / 0.3; if (k <= 0) return;
      const o = t > t1 - 0.15 ? Math.max(0, (t1 - t) / 0.15) : 1;
      octx.save(); octx.translate(SW / 2, ys[j]); const sc = backOut(k) * o; octx.scale(sc, sc);
      shadowTxt(s, 0, 0, Math.round(size * 0.68), col); octx.restore();
    });
  }
  // small infected counter
  if (t > D.t_drop) {
    const [h, inf] = counts(fr);
    const pop = 1 + 0.2 * Math.max(0, 1 - since(CHANGES.i, t) / 0.2);
    const a0 = Math.min(1, (t - D.t_drop) / 0.4);
    octx.save(); octx.globalAlpha = a0; octx.translate(SW / 2, 1500); octx.scale(pop, pop);
    txt('INFECTED: ' + inf, 0, 0, 48, '#8ff05a', 1, 8);
    octx.restore();
  }
  if (t < 0.35) { octx.fillStyle = `rgba(0,0,0,${1 - t / 0.35})`; octx.fillRect(0, 0, SW, SH); }
}


// precompute turn / panic start times per villager per frame
const TURN = [], PANIC = [];
for (let i = 0; i < N; i++) {
  const tu = new Float32Array(D.nf), pa = new Float32Array(D.nf);
  let ts = -1, ps = -1, prev = -1, slow = 0;
  for (let f = 0; f < D.nf; f++) {
    const d = D.frames[f][i], t = f / FPS;
    if (d[2] === 1 && prev !== 1) ts = t;
    if (d[2] === 0 && t > D.t_rel) {
      if (d[5] > 50) { if (ps < 0) ps = t; slow = 0; }
      else if (ps >= 0 && t - ps > 0.7) { slow += 1 / FPS; if (slow > 1.2) ps = -1; }
    } else if (d[2] !== 0) ps = -1;
    tu[f] = ts; pa[f] = ps; prev = d[2];
  }
  TURN.push(tu); PANIC.push(pa);
}

// ---------- per-frame update ----------
const tmpC = new THREE.Color();
function update(f) {
  const t = f / FPS;
  const fr = D.frames[f];
  const shake = fr[N], occ = fr[N + 1];
  const night = ss(22.8, 24.4, t);
  scene.background.lerpColors(DAY_SKY, NIGHT_SKY, night);
  scene.fog.color.copy(scene.background);
  sun.intensity = lerp(2.4, 0.5, night); sun.color.lerpColors(new THREE.Color('#fff4dd'), new THREE.Color('#8fa0ff'), night);
  hemi.intensity = lerp(1.6, 0.55, night); hemi.color.lerpColors(new THREE.Color('#ffffff'), new THREE.Color('#6a6ad0'), night);
  water.material.color.lerpColors(new THREE.Color('#3ea7f2'), new THREE.Color('#1d3f8a'), night);
  winMat.emissiveIntensity = lerp(0, 1.6, night);
  fireLight.intensity = lerp(20, 160, night);
  flames.forEach((fl, k) => { const s = 1 + 0.15 * Math.sin(t * 14 + k * 2) + 0.08 * Math.sin(t * 23 + k); fl.scale.set(1, s, 1); });
  // houses
  houses.forEach((h, k) => {
    h.g.position.x = Math.sin(t * 70 + k) * 0.35 * shake[k];
    h.g.rotation.z = Math.sin(t * 55 + k) * 0.015 * shake[k];
    h.boards.visible = occ[k] > 0; h.eyes.visible = occ[k] > 0;
    if (occ[k] > 0) h.eyes.position.x = Math.sin(t * 2.3 + k) * 0.3;
    h.smoke.forEach((sm, j) => {
      const ph = (t * 0.45 + j / 3 + k * 0.17) % 1;
      sm.visible = occ[k] === 0;
      sm.position.set(h.chimney.x + Math.sin(ph * 6 + k) * 0.6, h.chimney.y + 1.8 + ph * 5, h.chimney.z);
      sm.scale.setScalar(0.6 + ph * 1.2); sm.material.opacity = 0.6 * (1 - ph);
    });
  });
  // villagers
  for (let i = 0; i < N; i++) {
    const v = V[i], d = fr[i];
    const [x, z] = P(d[0], d[1]);
    const st = d[2], head = d[3], walk = d[4], spd = d[5];
    v.root.visible = st !== 3;
    if (st === 3) continue;
    let zk = 0, shk = 0;
    v.turnT = TURN[i][f]; v.panicT = PANIC[i][f];
    if (st === 1) {
      const len = i === PZ ? D.t_pz - D.t_drop : 0.6;
      const p = Math.min(1, (t - v.turnT) / len); zk = ss(0, 1, p); shk = 0.25 * Math.sin(Math.PI * p) + 0.08;
    } else if (st === 2) zk = 1;
    const scared = st === 0 && v.panicT >= 0;
    const moving0 = 0;
    const moving = spd > 3;
    const ph = walk * 1.0;
    const bob = moving ? Math.abs(Math.sin(ph)) * 0.45 : 0;
    const jx = Math.sin(t * 60 + i) * shk + (scared ? Math.sin(t * 50 + i) * 0.05 : 0);
    const idleAct = st === 0 && !scared && !moving ? v.act : 'walk';
    v.root.position.set(x + jx, 0, z);
    v.root.rotation.y = Math.PI / 2 - head;
    v.body.position.y = bob - (idleAct === 'sit' ? 0.55 : 0);
    v.body.rotation.set(0, 0, 0);
    // colors
    v.skinMat.color.lerpColors(v.skin0, ZGREEN, zk);
    v.skinMat.emissive.setRGB(0.25 * zk * night, 0.7 * zk * night, 0.15 * zk * night);
    tmpC.copy(v.tunic0).lerp(new THREE.Color('#6f7a5a'), zk * 0.55); v.tunicMat.color.copy(tmpC);
    // limbs
    const [aL, aR] = v.arms;
    aL.rotation.set(0, 0, 0); aR.rotation.set(0, 0, 0);
    if (st === 2 || (st === 1 && zk > 0.6)) {
      const w = Math.sin(t * 6 + i) * 0.15;
      aL.rotation.x = -1.45 + w; aR.rotation.x = -1.5 - w;
      v.body.rotation.z = Math.sin(t * 5 + i) * 0.12; v.body.rotation.x = 0.15;
    } else if (scared) {
      aL.rotation.z = -2.5 + Math.sin(t * 28 + i) * 0.35; aR.rotation.z = 2.5 + Math.sin(t * 28 + i + 1) * 0.35;
    } else if (moving) {
      aL.rotation.x = Math.sin(ph) * 0.7; aR.rotation.x = -Math.sin(ph) * 0.7;
    } else if (idleAct === 'chop') {
      const sw = Math.sin(t * 7 + v.seed); aR.rotation.x = -1.2 - sw * 1.1; v.body.rotation.x = 0.1 + Math.max(0, sw) * 0.15;
    } else if (idleAct === 'fish') {
      aR.rotation.x = -0.9 + Math.sin(t * 1.5 + v.seed) * 0.08;
    } else if (idleAct === 'farm') {
      const sw = Math.sin(t * 4 + v.seed); aR.rotation.x = -0.7 - sw * 0.6; aL.rotation.x = -0.4 - sw * 0.4; v.body.rotation.x = 0.25 + sw * 0.1;
    } else if (idleAct === 'sit') {
      v.body.rotation.z = Math.sin(t * 2 + v.seed) * 0.06;
      if (Math.sin(t * 0.9 + v.seed * 2) > 0.5) { aL.rotation.z = -0.6 - Math.abs(Math.sin(t * 6 + v.seed)) * 0.5; }
    }
    if (v.tool) v.tool.visible = st === 0 && !scared && !moving;
    v.feet.forEach((ft, s) => { const lift = moving ? Math.max(0, Math.sin(ph + s * Math.PI)) * 0.5 : 0; ft.position.y = 0.3 + lift; ft.position.z = 0.1 + (moving ? Math.sin(ph + s * Math.PI) * 0.35 : 0); ft.visible = idleAct !== 'sit'; });
    // face
    let fk;
    if (st === 2) fk = 'zombie';
    else if (st === 1) fk = zk > 0.15 ? 'swirl' : 'scared';
    else if (scared) fk = 'scared';
    else {
      const happy = (idleAct === 'sit' && Math.sin(t * 0.9 + v.seed * 2) > 0.4) || ((t + v.seed * 3) % 9 < 1.2 && !moving);
      fk = happy ? 'happy' : ((t + v.blink) % 3.7 < 0.13 ? 'blink' : 'calm');
    }
    if (v.faceMat.map !== FACES[fk]) { v.faceMat.map = FACES[fk]; v.faceMat.needsUpdate = true; }
    v.head.rotation.x = st === 2 ? -0.05 + Math.sin(t * 4 + i) * 0.15 : -0.32;
    v.head.rotation.z = st === 2 ? Math.sin(t * 3 + i) * 0.25 : 0;
    // bubbles
    let bk = null, ba = 0;
    if (scared && t - v.panicT < 1.1) { bk = '!'; ba = t - v.panicT; }
    else if (st === 1 && i === PZ && t - v.turnT < 0.9) { bk = '?'; ba = t - v.turnT; }
    else if (st === 0 && !scared && !moving && t < D.t_drop && ((t + v.seed * 5) % 11) < 1.3) { bk = 'heart'; ba = (t + v.seed * 5) % 11; }
    if (bk) {
      v.bub.visible = true; if (v.bub.material.map !== BUB[bk]) { v.bub.material.map = BUB[bk]; v.bub.material.needsUpdate = true; }
      const s = 2.6 * backOut(ba / 0.25); v.bub.scale.set(s, s, 1); v.bub.position.set(0.8, 7.1 + (bk === 'heart' ? ba * 0.8 : 0), 0);
    } else v.bub.visible = false;
    v.aura.material.opacity = st === 1 ? 0.25 + 0.15 * Math.sin(t * 20) : 0;
    v.aura.scale.setScalar(st === 1 ? 1 + 0.1 * Math.sin(t * 15) : 1);
  }
  // pipette
  const td = D.t_drop;
  const vis = t > td - 2.6 && t < td + 2.2;
  pip.visible = vis; drop.visible = false; splash.visible = false;
  if (vis) {
    let k;
    if (t < td - 0.7) k = ss(td - 2.6, td - 0.9, t); else if (t < td + 0.6) k = 1; else k = 1 - ss(td + 0.6, td + 2.0, t);
    const tipY = lerp(70, 8.2, k);
    pip.position.set(pzPos[0], tipY, pzPos[1]);
    const sq = (t > td - 0.7 && t < td - 0.2) ? Math.sin((t - td + 0.7) / 0.5 * Math.PI) : 0;
    pip.userData.bulb.scale.set(1 - 0.25 * sq, 1.6 * (1 - 0.1 * sq), 1 - 0.25 * sq);
    if (t > td - 0.42 && t < td) { drop.visible = true; const p = (t - td + 0.42) / 0.42; drop.position.set(pzPos[0], lerp(7.8, 4.9, p * p), pzPos[1]); }
  }
  if (t >= td && t < td + 0.9) { splash.visible = true; const a = t - td; splash.position.set(pzPos[0], 0.3, pzPos[1]); splash.scale.setScalar(1 + a * 9); splash.material.opacity = Math.max(0, 1 - a / 0.9); }
  // effects from events
  let pi = 0, wi = 0;
  for (const e of D.events) {
    const a = t - e[0]; if (a < 0 || a > 1.0) continue;
    const [ex, ez] = P(e[2], e[3]);
    if (e[1] === 'bite' || e[1] === 'drop') {
      for (let j = 0; j < 7 && pi < puffs.length && a < 0.8; j++) {
        const m = puffs[pi++]; const ang = j / 7 * Math.PI * 2 + e[0];
        m.visible = true; const r = 0.5 + a * 4.5;
        m.position.set(ex + Math.cos(ang) * r, 2.5 + a * 3 + Math.sin(j * 3) * 0.6, ez + Math.sin(ang) * r); m.material.color.set('#8cf060');
        m.scale.setScalar(Math.max(0.05, 0.9 * (1 - a / 0.8) + 0.2)); m.material.opacity = 0.75 * (1 - a / 0.8);
      }
      if (false) { const s = words[wi++]; s.visible = true; if (s.material.map !== PLUS1) { s.material.map = PLUS1; s.material.needsUpdate = true; } s.position.set(ex, 8 + a * 3, ez); s.scale.set(6, 2.4, 1); s.material.opacity = Math.max(0, 1 - a); }
    } else if (e[1] === 'hide') {
      for (let j = 0; j < 6 && pi < puffs.length && a < 0.6; j++) {
        const m = puffs[pi++]; const ang = j / 6 * Math.PI * 2;
        m.visible = true; const r = 1 + a * 6; m.position.set(ex + Math.cos(ang) * r, 0.8, ez + Math.sin(ang) * r);
        m.scale.setScalar(0.9 * (1 - a / 0.6) + 0.1); m.material.opacity = 0.8 * (1 - a / 0.6);
        m.material.color.set('#efe6d4');
      }
      if (false) { const s = words[wi++]; s.visible = true; if (s.material.map !== SLAM) { s.material.map = SLAM; s.material.needsUpdate = true; } s.position.set(ex, 13 + a * 1.5, ez); const sc = backOut(a / 0.2); s.scale.set(9 * sc, 3.6 * sc, 1); s.material.opacity = Math.max(0, 1 - a); }
    }
  }
  for (let j = pi; j < puffs.length; j++) puffs[j].visible = false;
  for (let j = wi; j < words.length; j++) words[j].visible = false;
  cameraAt(t, f);
}

window.renderFrame = (f) => {
  update(f);
  renderer.render(scene, camera);
  octx.drawImage(renderer.domElement, 0, 0);
  drawOverlay(f / FPS, f);
  return out.toDataURL('image/jpeg', 0.92);
};
window.READY = true;
