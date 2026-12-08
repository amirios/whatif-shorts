// Reusable low-poly props for What If shorts. Import with:
//   import * as P from './props.js';   (copy this file next to scene.html)
// Every builder returns a THREE.Group whose origin sits on the floor (y = 0) unless noted.
// Pass a seeded rnd() so scenes are deterministic. Use P.scatter() to dress a room fast.
import * as THREE from 'three';

const M = (color, o = {}) => new THREE.MeshStandardMaterial(Object.assign({color, roughness: 0.8}, o));
const box = (w, h, d, mat) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
const cyl = (rt, rb, h, mat, seg = 16) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat);
const sph = (r, mat, ws = 16, hs = 12) => new THREE.Mesh(new THREE.SphereGeometry(r, ws, hs), mat);
const at = (o, x, y, z) => { o.position.set(x, y, z); return o; };
const pick = (rnd, a) => a[Math.floor(rnd() * a.length) % a.length];
export const PALETTE = {
  warm: [0xe07a5f, 0xf2cc8f, 0x81b29a, 0x3d405b, 0xf4f1de, 0xd4a373, 0x9c6644],
  cool: [0x264653, 0x2a9d8f, 0xe9c46a, 0xf4a261, 0xe76f51, 0x8ecae6, 0x219ebc],
  pastel: [0xffadad, 0xffd6a5, 0xfdffb6, 0xcaffbf, 0x9bf6ff, 0xa0c4ff, 0xbdb2ff],
};

// ---------- home ----------
export function plant(rnd, s = 1) {
  const g = new THREE.Group();
  g.add(at(cyl(0.16 * s, 0.12 * s, 0.26 * s, M(pick(rnd, [0xc86b4a, 0xe8e2d4, 0x3a3a44]))), 0, 0.13 * s, 0));
  const leaf = M(pick(rnd, [0x3f7d4f, 0x5a9a5a, 0x2e6b46]), {flatShading: true});
  const n = 7 + Math.floor(rnd() * 6);
  for (let i = 0; i < n; i++) {
    const l = new THREE.Mesh(new THREE.ConeGeometry(0.07 * s, (0.35 + rnd() * 0.35) * s, 5), leaf);
    const a = rnd() * Math.PI * 2, tilt = 0.3 + rnd() * 0.6;
    l.position.set(Math.cos(a) * 0.06 * s, (0.4 + rnd() * 0.15) * s, Math.sin(a) * 0.06 * s);
    l.rotation.set(Math.sin(a) * tilt, 0, -Math.cos(a) * tilt);
    g.add(l);
  }
  return g;
}
export function bookshelf(rnd, w = 1.2, h = 1.8) {
  const g = new THREE.Group(), wood = M(pick(rnd, [0x8b5e3c, 0xd9c3a5, 0x2f2a28]));
  g.add(at(box(w, 0.04, 0.32, wood), 0, 0.02, 0), at(box(w, 0.04, 0.32, wood), 0, h, 0));
  g.add(at(box(0.04, h, 0.32, wood), -w / 2, h / 2, 0), at(box(0.04, h, 0.32, wood), w / 2, h / 2, 0));
  const rows = Math.floor(h / 0.42);
  for (let r = 0; r < rows; r++) {
    const y = 0.04 + r * (h / rows);
    if (r) g.add(at(box(w, 0.03, 0.3, wood), 0, y, 0));
    let x = -w / 2 + 0.05;
    while (x < w / 2 - 0.12) {
      if (rnd() < 0.12) { // little object instead of a book
        const o = rnd() < 0.5 ? plant(rnd, 0.35) : at(sph(0.05, M(pick(rnd, PALETTE.pastel))), 0, 0.05, 0);
        g.add(at(o, x + 0.06, y + 0.02, 0)); x += 0.16; continue;
      }
      const bw = 0.03 + rnd() * 0.04, bh = 0.2 + rnd() * 0.14;
      const b = at(box(bw, bh, 0.22, M(pick(rnd, [...PALETTE.warm, ...PALETTE.cool]))), x + bw / 2, y + bh / 2 + 0.015, 0);
      if (rnd() < 0.1) b.rotation.z = 0.25;
      g.add(b); x += bw + 0.005;
    }
  }
  return g;
}
export function lamp(rnd, on = true) {
  const g = new THREE.Group(), c = pick(rnd, [0xf6e3c0, 0xe8a87c, 0xc3e6e0]);
  g.add(at(cyl(0.12, 0.14, 0.03, M(0x333333)), 0, 0.015, 0), at(cyl(0.015, 0.015, 0.5, M(0x333333)), 0, 0.27, 0));
  const shade = at(cyl(0.12, 0.2, 0.22, M(c, {emissive: on ? 0xffb060 : 0, emissiveIntensity: 0.9, side: THREE.DoubleSide}), 20), 0, 0.58, 0);
  shade.geometry = new THREE.CylinderGeometry(0.12, 0.2, 0.22, 20, 1, true);
  g.add(shade);
  if (on) { const l = new THREE.PointLight(0xffb070, 3, 5, 1.6); l.position.y = 0.55; g.add(l); }
  return g;
}
export function mug(rnd) {
  const g = new THREE.Group(), m = M(pick(rnd, PALETTE.pastel));
  g.add(at(cyl(0.045, 0.04, 0.1, m), 0, 0.05, 0));
  const h = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.008, 6, 12, Math.PI), m); h.position.set(0.05, 0.05, 0); h.rotation.z = -Math.PI / 2; g.add(h);
  return g;
}
export function desk(rnd) {
  const g = new THREE.Group(), wood = M(pick(rnd, [0xc49a6c, 0xeeeeee, 0x4a3b30]));
  g.add(at(box(1.4, 0.05, 0.7, wood), 0, 0.75, 0));
  for (const [x, z] of [[-0.65, -0.3], [0.65, -0.3], [-0.65, 0.3], [0.65, 0.3]]) g.add(at(box(0.05, 0.75, 0.05, wood), x, 0.375, z));
  // laptop with glowing screen
  const lap = new THREE.Group();
  lap.add(at(box(0.4, 0.02, 0.28, M(0x9a9ca3, {metalness: 0.4})), 0, 0.01, 0));
  const scr = at(box(0.4, 0.26, 0.015, M(0x111111, {emissive: 0x7fa8ff, emissiveIntensity: 0.8})), 0, 0.14, -0.14); scr.rotation.x = -0.25; lap.add(scr);
  g.add(at(lap, 0, 0.775, 0));
  g.add(at(mug(rnd), 0.45, 0.775, 0.1), at(plant(rnd, 0.45), -0.55, 0.775, -0.15));
  for (let i = 0; i < 4; i++) { const n = at(box(0.07, 0.002, 0.07, M(pick(rnd, [0xfff07a, 0xffa7c4, 0x9be7ff]))), 0.3 + rnd() * 0.2, 0.776, -0.2 + rnd() * 0.15); n.rotation.y = rnd(); g.add(n); }
  return g;
}
export function bed(rnd) {
  const g = new THREE.Group();
  g.add(at(box(1.6, 0.35, 2.1, M(0x7a5a44)), 0, 0.175, 0));
  g.add(at(box(1.62, 0.18, 1.4, M(pick(rnd, PALETTE.cool), {roughness: 1})), 0, 0.42, 0.3));
  g.add(at(box(0.6, 0.15, 0.4, M(0xf2efe8)), -0.38, 0.43, -0.78), at(box(0.6, 0.15, 0.4, M(0xf2efe8)), 0.38, 0.43, -0.78));
  g.add(at(box(1.6, 0.8, 0.08, M(0x6a4a36)), 0, 0.5, -1.06));
  return g;
}
export function sofa(rnd) {
  const g = new THREE.Group(), c = M(pick(rnd, [0x5b7c99, 0xb56576, 0x6d8b74, 0xd9a05b]), {roughness: 1});
  g.add(at(box(2, 0.4, 0.9, c), 0, 0.3, 0), at(box(2, 0.6, 0.2, c), 0, 0.6, -0.35));
  g.add(at(box(0.2, 0.55, 0.9, c), -1, 0.4, 0), at(box(0.2, 0.55, 0.9, c), 1, 0.4, 0));
  for (const x of [-0.55, 0.55]) { const p = at(box(0.4, 0.35, 0.12, M(pick(rnd, PALETTE.pastel))), x, 0.68, -0.22); p.rotation.x = -0.2; g.add(p); }
  return g;
}
export function rug(rnd, w = 2.4, d = 1.6) {
  const g = new THREE.Group(), cols = pick(rnd, [PALETTE.warm, PALETTE.cool, PALETTE.pastel]);
  for (let i = 0; i < 4; i++) g.add(at(box(w - i * 0.35, 0.01 + i * 0.002, d - i * 0.35, M(cols[i % cols.length], {roughness: 1})), 0, 0.005 + i * 0.002, 0));
  return g;
}
export function frame(rnd, w = 0.5, h = 0.4) { // hangs on a wall facing +z; origin at its centre
  const g = new THREE.Group();
  g.add(box(w, h, 0.03, M(pick(rnd, [0x222222, 0xd8c3a5, 0xffffff]))));
  const c = document.createElement('canvas'); c.width = 64; c.height = 48; const x = c.getContext('2d');
  x.fillStyle = `hsl(${rnd() * 360},50%,70%)`; x.fillRect(0, 0, 64, 48);
  for (let i = 0; i < 5; i++) { x.fillStyle = `hsl(${rnd() * 360},55%,${40 + rnd() * 30}%)`; x.beginPath(); x.arc(rnd() * 64, rnd() * 48, 6 + rnd() * 14, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  g.add(at(new THREE.Mesh(new THREE.PlaneGeometry(w * 0.85, h * 0.85), new THREE.MeshStandardMaterial({map: t})), 0, 0, 0.017));
  return g;
}
export function fairyLights(rnd, from, to, n = 24, sag = 0.25) { // world-space string of glowing bulbs
  const g = new THREE.Group(), cols = [0xffd27a, 0xff9aa2, 0x9ad8ff, 0xb5ffb0];
  for (let i = 0; i <= n; i++) {
    const u = i / n, p = new THREE.Vector3().lerpVectors(from, to, u); p.y -= Math.sin(u * Math.PI) * sag;
    g.add(at(sph(0.025, new THREE.MeshBasicMaterial({color: cols[i % 4]}), 8, 6), p.x, p.y, p.z));
  }
  return g;
}
export function clock(rnd) { // wall clock facing +z; call g.userData.set(hours, minutes)
  const g = new THREE.Group();
  const face = cyl(0.22, 0.22, 0.04, M(0xf7f3ea), 32); face.rotation.x = Math.PI / 2; g.add(face);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.02, 8, 32), M(0x2b2b2b)); g.add(rim);
  const hh = at(box(0.02, 0.12, 0.01, M(0x222222)), 0, 0, 0.03), mh = at(box(0.012, 0.18, 0.01, M(0x222222)), 0, 0, 0.035);
  hh.geometry.translate(0, 0.06, 0); mh.geometry.translate(0, 0.09, 0); g.add(hh, mh);
  g.userData.set = (h, m) => { mh.rotation.z = -m / 60 * Math.PI * 2; hh.rotation.z = -(h % 12 + m / 60) / 12 * Math.PI * 2; };
  return g;
}
export function cat(rnd, color = 0x45404c) { // sitting cat ~0.5 tall, faces +z. g.userData.head to animate.
  const g = new THREE.Group(), fur = M(color, {roughness: 0.85});
  const b = sph(1, fur); b.scale.set(0.2, 0.2, 0.3); b.position.y = 0.17; g.add(b);
  const c = sph(1, fur); c.scale.set(0.17, 0.22, 0.17); c.position.set(0, 0.28, 0.17); g.add(c);
  const head = new THREE.Group(); head.position.set(0, 0.5, 0.24); g.add(head);
  const sk = sph(0.15, fur); sk.scale.set(1.1, 0.95, 1); head.add(sk);
  for (const s of [-1, 1]) {
    const ear = new THREE.Mesh(new THREE.ConeGeometry(0.065, 0.14, 4), fur); ear.position.set(0.08 * s, 0.15, 0); ear.rotation.set(0, Math.PI / 4, -0.15 * s); head.add(ear);
    head.add(at(sph(0.03, M(0x9adf50, {emissive: 0x6ac030, emissiveIntensity: 0.6}), 12, 8), 0.06 * s, 0.02, 0.13));
    const pu = at(sph(0.012, new THREE.MeshBasicMaterial({color: 0}), 8, 6), 0.06 * s, 0.02, 0.157); pu.scale.set(0.7, 2.2, 0.6); head.add(pu);
  }
  head.add(at(sph(0.018, M(0xb07080), 8, 6), 0, -0.035, 0.15));
  const tail = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([0, 1, 2, 3, 4].map(i => new THREE.Vector3(Math.sin(i) * 0.05, 0.05 + i * 0.06, -0.28 - i * 0.05))), 16, 0.035, 8), fur);
  g.add(tail); g.userData.head = head;
  return g;
}

// ---------- outdoor ----------
export function tree(rnd, s = 1, kind = null) {
  const g = new THREE.Group(); kind = kind || pick(rnd, ['round', 'pine', 'round']);
  g.add(at(cyl(0.08 * s, 0.12 * s, 1.2 * s, M(0x6b4a2f)), 0, 0.6 * s, 0));
  const leaf = M(pick(rnd, [0x4f8a4b, 0x6aa84f, 0x3e7a5e, 0x8fb339]), {flatShading: true});
  if (kind === 'pine') for (let i = 0; i < 3; i++) g.add(at(new THREE.Mesh(new THREE.ConeGeometry((0.7 - i * 0.18) * s, 0.9 * s, 7), leaf), 0, (1.2 + i * 0.5) * s, 0));
  else for (let i = 0; i < 4; i++) g.add(at(new THREE.Mesh(new THREE.IcosahedronGeometry((0.45 + rnd() * 0.25) * s, 0), leaf), (rnd() - 0.5) * 0.5 * s, (1.5 + rnd() * 0.5) * s, (rnd() - 0.5) * 0.5 * s));
  return g;
}
export function car(rnd, color = null) { // ~4 m long along z
  const g = new THREE.Group(), body = M(color ?? pick(rnd, [0xd62828, 0xf77f00, 0x2a9d8f, 0xf1faee, 0x1d3557, 0xffb703]), {metalness: 0.3, roughness: 0.4});
  g.add(at(box(1.8, 0.6, 4, body), 0, 0.55, 0), at(box(1.6, 0.5, 2, body), 0, 1.05, -0.2));
  g.add(at(box(1.62, 0.4, 1.9, M(0x223344, {metalness: 0.6, roughness: 0.1})), 0, 1.07, -0.2));
  for (const [x, z] of [[-0.9, 1.3], [0.9, 1.3], [-0.9, -1.3], [0.9, -1.3]]) { const w = cyl(0.35, 0.35, 0.25, M(0x111111)); w.rotation.z = Math.PI / 2; g.add(at(w, x, 0.35, z)); }
  for (const x of [-0.6, 0.6]) g.add(at(box(0.3, 0.12, 0.02, new THREE.MeshBasicMaterial({color: 0xfff6d5})), x, 0.65, 2.01), at(box(0.3, 0.1, 0.02, new THREE.MeshBasicMaterial({color: 0xff2a2a})), x, 0.65, -2.01));
  return g;
}
export function streetLamp(rnd, on = true) {
  const g = new THREE.Group();
  g.add(at(cyl(0.06, 0.08, 4, M(0x2b2d31)), 0, 2, 0), at(box(0.8, 0.06, 0.06, M(0x2b2d31)), 0.4, 4, 0));
  g.add(at(sph(0.14, new THREE.MeshBasicMaterial({color: on ? 0xffd08a : 0x777777})), 0.75, 3.9, 0));
  if (on) { const l = new THREE.PointLight(0xffc070, 8, 12, 1.5); l.position.set(0.75, 3.8, 0); g.add(l); }
  return g;
}
export function bench(rnd) {
  const g = new THREE.Group(), w = M(0x9c6644), iron = M(0x2b2d31);
  for (let i = 0; i < 3; i++) g.add(at(box(1.6, 0.04, 0.12, w), 0, 0.45, -0.15 + i * 0.15));
  for (let i = 0; i < 2; i++) g.add(at(box(1.6, 0.12, 0.04, w), 0, 0.65 + i * 0.16, -0.25));
  for (const x of [-0.7, 0.7]) g.add(at(box(0.06, 0.45, 0.5, iron), x, 0.225, 0));
  return g;
}
export function bird(rnd) { // call g.userData.flap(t)
  const g = new THREE.Group(), m = M(pick(rnd, [0x333333, 0x5c4033, 0xf4f1de]), {side: THREE.DoubleSide});
  g.add(sph(0.08, m, 8, 6));
  const wl = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.08), m), wr = wl.clone();
  wl.geometry = wl.geometry.clone().translate(-0.11, 0, 0); wr.geometry = wr.geometry.clone().translate(0.11, 0, 0);
  wl.rotation.x = wr.rotation.x = -Math.PI / 2; g.add(wl, wr);
  g.userData.flap = (t) => { const a = Math.sin(t * 14) * 0.7; wl.rotation.y = a; wr.rotation.y = -a; };
  return g;
}
export function house(rnd, w = 6, h = 4, d = 6) {
  const g = new THREE.Group(), wall = M(pick(rnd, [0xf4f1de, 0xe9c46a, 0xa8dadc, 0xf28482, 0xcdb4db]));
  g.add(at(box(w, h, d, wall), 0, h / 2, 0));
  const roof = new THREE.Mesh(new THREE.ConeGeometry(Math.hypot(w, d) / 2 * 1.05, h * 0.6, 4), M(pick(rnd, [0x6d2e46, 0x3d405b, 0x9c6644]), {flatShading: true}));
  roof.rotation.y = Math.PI / 4; g.add(at(roof, 0, h + h * 0.3, 0));
  for (const x of [-w / 4, w / 4]) g.add(at(box(0.9, 0.9, 0.05, M(0x223344, {emissive: rnd() < 0.6 ? 0xffc070 : 0, emissiveIntensity: 1})), x, h * 0.6, d / 2 + 0.01));
  g.add(at(box(0.9, 1.8, 0.05, M(0x6b4a2f)), 0, 0.9, d / 2 + 0.01));
  return g;
}

// ---------- space / sci-fi ----------
export function planet(rnd, r = 50, color = null, ring = false) {
  const g = new THREE.Group();
  g.add(sph(r, M(color ?? pick(rnd, [0xd9a066, 0x6fa8dc, 0xc27ba0, 0x93c47d]), {roughness: 1}), 48, 32));
  if (ring) { const rg = new THREE.Mesh(new THREE.RingGeometry(r * 1.4, r * 2.1, 64), M(0xe8d8b0, {side: THREE.DoubleSide, transparent: true, opacity: 0.7})); rg.rotation.x = Math.PI / 2.3; g.add(rg); }
  return g;
}
export function asteroid(rnd, r = 1) {
  const geo = new THREE.IcosahedronGeometry(r, 1), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * (0.75 + rnd() * 0.5), p.getY(i) * (0.75 + rnd() * 0.5), p.getZ(i) * (0.75 + rnd() * 0.5));
  geo.computeVertexNormals();
  return new THREE.Mesh(geo, M(0x7a7068, {flatShading: true, roughness: 1}));
}
export function hologram(rnd, w = 0.6, h = 0.4, color = 0x6ff7ff) { // floating UI panel facing +z
  const g = new THREE.Group(), mat = new THREE.MeshBasicMaterial({color, transparent: true, opacity: 0.25, side: THREE.DoubleSide});
  g.add(new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat));
  for (let i = 0; i < 5; i++) g.add(at(new THREE.Mesh(new THREE.PlaneGeometry(w * (0.3 + rnd() * 0.5), 0.015), new THREE.MeshBasicMaterial({color, transparent: true, opacity: 0.8})), -w * 0.1, h * 0.35 - i * h * 0.15, 0.001));
  return g;
}

// ---------- ambience ----------
export function dust(rnd, n, size, center, spread, color = 0xfff4d6) { // Points; animate with P.drift(points, t)
  const geo = new THREE.BufferGeometry(), p = [];
  for (let i = 0; i < n; i++) p.push(center.x + (rnd() - 0.5) * spread.x, center.y + (rnd() - 0.5) * spread.y, center.z + (rnd() - 0.5) * spread.z);
  geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({color, size, transparent: true, opacity: 0.7, depthWrite: false}));
  pts.userData.base = Float32Array.from(p);
  return pts;
}
export function drift(points, t, amp = 0.05) {
  const a = points.geometry.attributes.position, b = points.userData.base;
  for (let i = 0; i < a.count; i++) a.setXYZ(i, b[i * 3] + Math.sin(t * 0.5 + i) * amp, b[i * 3 + 1] + Math.sin(t * 0.3 + i * 1.7) * amp, b[i * 3 + 2] + Math.cos(t * 0.4 + i) * amp);
  a.needsUpdate = true;
}

// Dress an area with random small props (books, mugs, plants, frames...). Returns the group.
export function scatter(rnd, area, count, kinds = ['plant', 'mug', 'books', 'ball']) {
  const g = new THREE.Group();
  for (let i = 0; i < count; i++) {
    const k = pick(rnd, kinds); let o;
    if (k === 'plant') o = plant(rnd, 0.5 + rnd() * 0.6);
    else if (k === 'mug') o = mug(rnd);
    else if (k === 'ball') o = at(sph(0.08, M(pick(rnd, PALETTE.pastel))), 0, 0.08, 0);
    else { o = new THREE.Group(); for (let j = 0; j < 3; j++) o.add(at(box(0.22, 0.04, 0.16, M(pick(rnd, PALETTE.warm))), 0, 0.02 + j * 0.04, 0)); }
    o.position.set(area.x0 + rnd() * (area.x1 - area.x0), area.y ?? 0, area.z0 + rnd() * (area.z1 - area.z0));
    o.rotation.y = rnd() * Math.PI * 2; g.add(o);
  }
  return g;
}
