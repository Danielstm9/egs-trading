// Camion articulé : tracteur, semi-remorque à rideaux coulissants, roues, palettes.
// Repère local : +x = avant, y = haut, +z = flanc droit. Unités = mètres.
import * as T from '../vendor/three.bundle.min.js';
import { LOGO } from './assets.js';

export const WHEEL_R = 0.53;
export const AXLES = [-6.4, -7.7, -9.0]; // essieux de la remorque, depuis le pivot
export const FRONT = 1.4, REAR = -12.2, FLOOR = 1.2, ROOF = 4.0;

const std = (color, roughness = 0.5, metalness = 0, extra = {}) =>
  new T.MeshStandardMaterial({ color, roughness, metalness, ...extra });

export const M = {
  paint: new T.MeshPhysicalMaterial({ color: 0x6b1c30, roughness: 0.32, metalness: 0.35, clearcoat: 1, clearcoatRoughness: 0.08 }),
  dark: std(0x101012, 0.6, 0.3),
  steel: std(0xa9a7a8, 0.34, 0.95),
  chrome: std(0xe4e2e2, 0.12, 1),
  rubber: std(0x131314, 0.78),
  glass: new T.MeshPhysicalMaterial({ color: 0x08080b, roughness: 0.05, metalness: 0.2, clearcoat: 1 }),
  white: std(0xe9e6e5, 0.5),
  wood: std(0xa97b4d, 0.85),
  floor: std(0x5b4636, 0.8),
  head: std(0xffffff, 0.3, 0, { emissive: 0xfff0dc, emissiveIntensity: 9 }),
  tail: std(0x550008, 0.4, 0, { emissive: 0xff1020, emissiveIntensity: 3.5 }),
  amber: std(0x663300, 0.4, 0, { emissive: 0xff8a20, emissiveIntensity: 3.5 }),
};

export class Bag {
  constructor() { this.m = new Map(); }
  add(mat, geo) {
    if (geo.index) geo = geo.toNonIndexed();
    for (const k of Object.keys(geo.attributes)) if (!['position', 'normal', 'uv'].includes(k)) geo.deleteAttribute(k);
    if (!this.m.has(mat)) this.m.set(mat, []);
    this.m.get(mat).push(geo);
    return this;
  }
  box(mat, w, h, d, x, y, z, r = 0) {
    const g = r ? new T.RoundedBoxGeometry(w, h, d, 2, r) : new T.BoxGeometry(w, h, d);
    return this.add(mat, g.translate(x, y, z));
  }
  cyl(mat, r, len, x, y, z, axis = 'y', seg = 24) {
    const g = new T.CylinderGeometry(r, r, len, seg);
    if (axis === 'z') g.rotateX(Math.PI / 2);
    if (axis === 'x') g.rotateZ(Math.PI / 2);
    return this.add(mat, g.translate(x, y, z));
  }
  build(shadow = true) {
    const group = new T.Group();
    for (const [mat, list] of this.m) {
      const mesh = new T.Mesh(T.mergeGeometries(list), mat);
      mesh.castShadow = mesh.receiveShadow = shadow;
      group.add(mesh);
    }
    return group;
  }
}

export function canvasTexture(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const t = new T.CanvasTexture(c);
  t.colorSpace = T.SRGBColorSpace;
  t.anisotropy = 8;
  const redraw = () => { draw(c.getContext('2d'), w, h); t.needsUpdate = true; };
  redraw();
  t.userData.redraw = redraw;
  return t;
}

const logo = new Image();
export const logoReady = new Promise((ok) => { logo.onload = ok; logo.onerror = ok; });
logo.src = LOGO;

/* ---------- Roue ---------- */
function wheelTemplate() {
  const bag = new Bag(), W = 0.36, h = W / 2;
  const tyre = [[0.30, -h + 0.03], [0.34, -h + 0.005], [0.42, -h - 0.004], [0.49, -h + 0.012], [0.518, -h + 0.05]];
  for (const z of [-0.09, 0, 0.09]) tyre.push([0.518, z - 0.014], [0.5, z - 0.01], [0.5, z + 0.01], [0.518, z + 0.014]);
  tyre.push([0.518, h - 0.05], [0.49, h - 0.012], [0.42, h + 0.004], [0.34, h - 0.005], [0.30, h - 0.03]);
  bag.add(M.rubber, new T.LatheGeometry(tyre.map((p) => new T.Vector2(...p)), 96).rotateX(Math.PI / 2));
  for (let i = 0; i < 60; i++) for (const s of [-1, 1]) {
    const g = new T.BoxGeometry(0.034, 0.02, 0.1).rotateY(0.25 * s).translate(0, 0.52, s * 0.135);
    bag.add(M.rubber, g.rotateZ((i + (s > 0 ? 0.5 : 0)) / 60 * Math.PI * 2));
  }
  const rim = [[0.30, h - 0.03], [0.302, h - 0.012], [0.285, h - 0.012], [0.272, h - 0.05], [0.262, h - 0.11]];
  bag.add(M.steel, new T.LatheGeometry(rim.map((p) => new T.Vector2(...p)).reverse(), 72).rotateX(Math.PI / 2));
  const disc = new T.Shape().absarc(0, 0, 0.266, 0, Math.PI * 2);
  for (let i = 0; i < 10; i++) {
    const a = i / 10 * Math.PI * 2;
    disc.holes.push(new T.Path().absarc(Math.cos(a) * 0.212, Math.sin(a) * 0.212, 0.03, 0, Math.PI * 2, true));
  }
  bag.add(M.steel, new T.ExtrudeGeometry(disc, { depth: 0.012, bevelSize: 0.005, bevelThickness: 0.005, bevelSegments: 3, curveSegments: 24 }).translate(0, 0, h - 0.125));
  const hub = [[0.165, h - 0.115], [0.16, h - 0.08], [0.105, h - 0.07], [0.098, h - 0.0], [0.08, h + 0.018], [0, h + 0.02]];
  bag.add(M.steel, new T.LatheGeometry(hub.map((p) => new T.Vector2(...p)).reverse(), 48).rotateX(Math.PI / 2));
  for (let i = 0; i < 10; i++) {
    const a = (i + 0.5) / 10 * Math.PI * 2;
    bag.add(M.chrome, new T.CylinderGeometry(0.0155, 0.0175, 0.045, 6).rotateX(Math.PI / 2).translate(Math.cos(a) * 0.135, Math.sin(a) * 0.135, h - 0.055));
  }
  bag.cyl(M.dark, 0.27, 0.02, 0, 0, h - 0.16, 'z', 40);
  const g = bag.build();
  // Marquage sur le flanc du pneu
  const tex = canvasTexture(1024, 1024, (c) => {
    c.clearRect(0, 0, 1024, 1024); c.translate(512, 512);
    c.fillStyle = '#d9d4d3'; c.textAlign = 'center'; c.textBaseline = 'middle';
    const ring = (txt, a0, px, step) => { c.font = `700 ${px}px Outfit, Arial, sans-serif`; [...txt].forEach((ch, i) => { c.save(); c.rotate(a0 + (i - (txt.length - 1) / 2) * step); c.fillText(ch, 0, -424); c.restore(); }); };
    ring('EGS TRADING', 0, 60, 0.115); ring('EGS TRADING', Math.PI, 60, 0.115);
    ring('385/65 R 22.5', Math.PI / 2, 34, 0.062); ring('385/65 R 22.5', -Math.PI / 2, 34, 0.062);
    c.setTransform(1, 0, 0, 1, 0, 0);
  });
  const side = new T.Mesh(new T.RingGeometry(0.33, 0.488, 96), std(0xb9b3b2, 0.7, 0, { map: tex, transparent: true, opacity: 0.75, depthWrite: false }));
  side.position.z = h + 0.0065;
  g.add(side);
  return g;
}

/* ---------- Rideau latéral ---------- */
function curtainTexture() {
  return canvasTexture(4096, 832, (c, w, h) => {
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.fillStyle = '#efebe9'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#5a1f2d'; c.beginPath(); c.moveTo(0, 0); c.lineTo(700, 0); c.bezierCurveTo(420, 260, 760, 560, 380, h); c.lineTo(0, h); c.fill();
    c.fillStyle = '#c9c3c1'; c.beginPath(); c.moveTo(700, 0); c.lineTo(790, 0); c.bezierCurveTo(510, 260, 850, 560, 470, h); c.lineTo(380, h); c.bezierCurveTo(760, 560, 420, 260, 700, 0); c.fill();
    if (logo.naturalWidth) c.drawImage(logo, 1200, 60, 2240, 2240 * logo.naturalHeight / logo.naturalWidth);
    c.fillStyle = 'rgba(0,0,0,.16)'; for (let x = 0; x < w; x += 146) c.fillRect(x, h - 70, 16, 70);
  });
}

class Curtain {
  constructor(tex, side, mirror) {
    this.n = 220; this.side = side; this.c = -1;
    const g = this.geo = new T.PlaneGeometry(1, 2.62, this.n, 1);
    if (mirror) { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setX(i, 1 - u.getX(i)); }
    this.mesh = new T.Mesh(g, std(0xffffff, 0.55, 0, { map: tex, side: T.DoubleSide }));
    this.mesh.position.set(0, (FLOOR + ROOF) / 2 - 0.05, side * 1.262);
    this.mesh.castShadow = this.mesh.receiveShadow = true;
    this.mesh.frustumCulled = false;
    this.set(1);
  }
  set(c) {
    if (Math.abs(c - this.c) < 1e-4) return;
    this.c = c;
    const p = this.geo.attributes.position, W = (FRONT - REAR - 0.1) * (0.05 + 0.95 * c), amp = 0.085 * (1 - c) + 0.009;
    for (let i = 0; i < p.count; i++) {
      const t = (i % (this.n + 1)) / this.n; // 0 = arrière, 1 = avant
      p.setX(i, FRONT - 0.05 - (1 - t) * W);
      p.setZ(i, Math.sin(t * Math.PI * 2 * 27) * amp * this.side * -1);
    }
    p.needsUpdate = true;
    this.geo.computeVertexNormals();
  }
}

/* ---------- Palettes ---------- */
export function palletKinds() {
  const carton = canvasTexture(256, 256, (c) => {
    c.fillStyle = '#b98c5c'; c.fillRect(0, 0, 256, 256);
    c.fillStyle = 'rgba(255,240,215,.4)'; c.fillRect(0, 112, 256, 30);
    c.fillStyle = '#f2ece6'; c.fillRect(150, 160, 78, 58); c.fillStyle = '#5a1f2d'; c.fillRect(158, 168, 30, 10);
    c.fillStyle = '#333'; for (let i = 0; i < 16; i++) c.fillRect(158 + i * 4, 186, i % 3 ? 1 : 3, 24);
    c.strokeStyle = 'rgba(60,35,15,.55)'; c.lineWidth = 6; c.strokeRect(0, 0, 256, 256);
  });
  const mats = { carton: std(0xffffff, 0.85, 0, { map: carton }), can: std(0x7d2439, 0.28, 0.75), lid: std(0xd9d6d5, 0.25, 0.95), sack: std(0xd8cdbd, 0.9), tray: std(0x2c2527, 0.8) };
  const make = (lite) => {
  const base = (b) => {
    for (const z of [-0.36, 0, 0.36]) b.box(M.wood, 1.18, 0.022, 0.12, 0, 0.011, z);
    for (const x of [-0.52, 0, 0.52]) for (const z of [-0.34, 0, 0.34]) b.box(M.wood, 0.14, 0.09, 0.1, x, 0.066, z);
    for (let i = 0; i < 7; i++) b.box(M.wood, 0.125, 0.022, 0.8, -0.53 + i * 0.177, 0.122, 0);
    return b;
  };
  const a = base(new Bag());
  for (let y = 0; y < 5; y++) for (let x = 0; x < 3; x++) for (let z = 0; z < 2; z++) a.box(mats.carton, 0.385, 0.375, 0.385, (x - 1) * 0.394, 0.325 + y * 0.382, (z - 0.5) * 0.394, lite ? 0 : 0.012);
  const b = base(new Bag());
  for (let y = 0; y < 8; y++) {
    b.box(mats.tray, 1.16, 0.045, 0.78, 0, 0.158 + y * 0.23, 0);
    for (let x = 0; x < 9; x++) for (let z = 0; z < 6; z++) {
      if (x > 0 && x < 8 && z > 0 && z < 5 && y < 7) continue;
      const X = (x - 4) * 0.128, Z = (z - 2.5) * 0.128;
      b.cyl(mats.can, 0.06, 0.165, X, 0.262 + y * 0.23, Z, 'y', lite ? 5 : 10); if (!lite) b.cyl(mats.lid, 0.053, 0.183, X, 0.262 + y * 0.23, Z, 'y', 10);
    }
  }
  const s = base(new Bag());
  for (let y = 0; y < 9; y++) for (let i = 0; i < 3; i++) s.box(mats.sack, 0.41, 0.185, 0.8, (i - 1) * 0.395 + (y % 2 ? 0.012 : -0.012), 0.222 + y * 0.178, y % 2 ? 0.015 : -0.015, lite ? 0 : 0.085);
  return [a, b, s].map((bag) => [...bag.m].map(([mat, list]) => ({ mat, geo: T.mergeGeometries(list) })));
  };
  return { full: make(false), lite: make(true) }; // « lite » : stock lointain de l'usine
}

/* ---------- Assemblage ---------- */
export function buildTruck(kinds) {
  const root = new T.Group(), tractor = new T.Group(), trailer = new T.Group();
  root.add(tractor, trailer);
  const wheels = [], tpl = wheelTemplate();
  const wheel = (parent, x, z, side) => {
    const g = new T.Group(), spin = tpl.clone();
    g.position.set(x, WHEEL_R, z); if (side < 0) g.rotation.y = Math.PI;
    g.add(spin); parent.add(g); wheels.push({ spin, side });
  };

  /* Tracteur */
  const b = new Bag();
  const side = new T.Shape();
  side.moveTo(-0.98, 0.95); side.lineTo(1.34, 0.95); side.lineTo(1.42, 1.25); side.lineTo(1.38, 2.0);
  side.quadraticCurveTo(1.3, 2.5, 1.12, 2.98); side.quadraticCurveTo(1.0, 3.2, 0.72, 3.36); side.lineTo(-0.35, 3.82); side.quadraticCurveTo(-0.6, 3.9, -0.98, 3.9); side.closePath();
  b.add(M.paint, new T.ExtrudeGeometry(side, { depth: 2.22, bevelSize: 0.09, bevelThickness: 0.12, bevelSegments: 6, curveSegments: 16 }).translate(0, 0, -1.11));
  // Pare-brise suivant la courbe de la cabine
  const ws = [], idx = [], N = 14;
  for (let i = 0; i <= N; i++) { const t = i / N; const q = new T.QuadraticBezierCurve(new T.Vector2(1.38, 2.0), new T.Vector2(1.3, 2.5), new T.Vector2(1.12, 2.98)).getPoint(0.04 + t * 0.92); for (const z of [-1.12, 1.12]) ws.push(q.x + 0.1, q.y + 0.01, z * (1 - t * 0.04)); if (i < N) { const k = i * 2; idx.push(k, k + 3, k + 1, k, k + 2, k + 3); } }
  const wg = new T.BufferGeometry(); wg.setAttribute('position', new T.Float32BufferAttribute(ws, 3)); wg.setAttribute('uv', new T.Float32BufferAttribute(new Array(ws.length / 3 * 2).fill(0), 2)); wg.setIndex(idx); wg.computeVertexNormals();
  const glassMat = M.glass.clone(); glassMat.side = T.DoubleSide; b.add(glassMat, wg);
  const win = new T.Shape(); win.moveTo(0.15, 2.02); win.lineTo(1.2, 2.02); win.quadraticCurveTo(1.12, 2.45, 0.96, 2.84); win.lineTo(0.15, 2.84); win.closePath();
  for (const s of [-1, 1]) {
    b.add(M.glass, new T.ExtrudeGeometry(win, { depth: 0.012, bevelSize: 0.02, bevelThickness: 0.006, bevelSegments: 2 }).translate(0, 0, s * 1.232 - 0.006));
    b.box(M.dark, 0.012, 1.95, 0.012, 0.08, 1.95, s * 1.232).box(M.dark, 0.012, 1.0, 0.012, 1.24, 1.5, s * 1.232);
    b.box(M.chrome, 0.2, 0.035, 0.03, 0.26, 1.82, s * 1.245, 0.012);
    b.box(M.dark, 0.3, 0.62, 0.12, 1.42, 2.55, s * 1.44, 0.05).box(M.dark, 0.05, 0.05, 0.28, 1.36, 2.85, s * 1.3);
    b.box(M.paint, 0.6, 1.9, 0.05, -1.25, 2.75, s * 1.17, 0.02);
    b.box(M.paint, 1.7, 0.5, 0.07, -2.05, 0.72, s * 1.18, 0.03);
    b.cyl(M.steel, 0.31, 1.3, -2.0, 0.88, s * 0.86, 'x', 32);
    b.box(M.dark, 0.5, 0.07, 0.34, -0.82, 0.62, s * 1.1).box(M.dark, 0.5, 0.07, 0.34, -0.82, 0.92, s * 1.1);
    const arch = (x, r) => b.add(M.dark, new T.TorusGeometry(r, 0.045, 8, 28, Math.PI).scale(1, 1, 3.6).translate(x, WHEEL_R + 0.04, s * 1.08));
    arch(0, 0.63); arch(-3.7, 0.63);
    b.box(M.head, 0.03, 0.12, 0.36, 1.53, 0.87, s * 0.9, 0.012).box(M.head, 0.02, 0.03, 0.42, 1.535, 0.98, s * 0.88);
    b.box(M.amber, 0.03, 0.06, 0.08, 1.52, 0.87, s * 1.14);
    b.box(M.amber, 0.06, 0.035, 0.14, 0.86, 3.44, s * 0.92);
    b.box(M.tail, 0.03, 0.12, 0.38, -4.62, 0.86, s * 0.9);
  }
  for (const z of [-0.3, 0.3]) b.box(M.amber, 0.06, 0.035, 0.14, 0.86, 3.44, z);
  b.box(M.dark, 0.05, 0.9, 1.78, 1.52, 1.46, 0, 0.02);
  for (let i = 0; i < 6; i++) b.box(M.steel, 0.03, 0.028, 1.7, 1.555, 1.12 + i * 0.135, 0);
  b.box(M.paint, 0.36, 0.52, 2.44, 1.34, 0.64, 0, 0.09).box(M.dark, 0.05, 0.16, 1.2, 1.52, 0.55, 0, 0.02);
  b.box(M.white, 0.012, 0.11, 0.52, 1.553, 0.55, 0);
  b.box(M.dark, 0.24, 0.05, 2.2, 1.4, 3.16, 0, 0.02);
  for (const z of [-0.4, 0.4]) b.box(M.dark, 6.1, 0.24, 0.08, -1.6, 0.86, z);
  b.cyl(M.dark, 0.5, 0.08, -3.2, 1.07, 0, 'y', 32).box(M.dark, 0.3, 1.5, 0.5, -1.35, 1.75, 0);
  b.box(M.dark, 0.14, 0.14, 2.0, 0, WHEEL_R, 0).box(M.dark, 0.16, 0.16, 2.0, -3.7, WHEEL_R, 0);
  b.box(M.dark, 2.2, 0.35, 1.9, 0.2, 0.86, 0);
  tractor.add(b.build());
  // Calandre : le logo
  const lt = canvasTexture(1024, 300, (c) => { c.clearRect(0, 0, 1024, 300); if (logo.naturalWidth) c.drawImage(logo, 0, 0, 1024, 300); c.globalCompositeOperation = 'source-in'; c.fillStyle = '#fff'; c.fillRect(0, 0, 1024, 300); c.globalCompositeOperation = 'source-over'; });
  const badge = (w, x, y, z, ry, parent) => { const m = new T.Mesh(new T.PlaneGeometry(w, w * 0.293), std(0xffffff, 0.4, 0, { map: lt, transparent: true })); m.position.set(x, y, z); m.rotation.y = ry; parent.add(m); };
  badge(1.15, 1.59, 1.66, 0, Math.PI / 2, tractor);
  badge(0.86, 0.66, 1.42, 1.234, 0, tractor);
  for (const s of [-1, 1]) { wheel(tractor, 0, s * 1.05, s); wheel(tractor, -3.7, s * 1.03, s); wheel(tractor, -3.7, s * 0.72, s); }

  /* Remorque : origine = pivot d'attelage */
  const t = new Bag(), L = FRONT - REAR, cx = (FRONT + REAR) / 2;
  t.box(M.floor, L, 0.06, 2.48, cx, FLOOR - 0.03, 0);
  t.box(M.dark, L, 0.12, 0.05, cx, FLOOR - 0.08, 1.25).box(M.dark, L, 0.12, 0.05, cx, FLOOR - 0.08, -1.25);
  for (const z of [-0.5, 0.5]) t.box(M.dark, L - 1, 0.28, 0.1, cx, FLOOR - 0.24, z);
  for (let x = REAR + 0.6; x < FRONT; x += 1.2) t.box(M.dark, 0.06, 0.12, 2.4, x, FLOOR - 0.13, 0);
  t.box(M.paint, L, 0.05, 2.52, cx, ROOF, 0);
  for (const z of [-1.24, 1.24]) t.box(M.steel, L, 0.13, 0.07, cx, ROOF - 0.05, z);
  t.box(M.floor, L - 0.2, 0.02, 2.36, cx, ROOF - 0.04, 0);
  t.box(M.white, 0.06, ROOF - FLOOR, 2.5, FRONT - 0.03, (ROOF + FLOOR) / 2, 0);
  for (const s of [-1, 1]) {
    for (const x of [REAR + 0.05, FRONT - 0.08]) t.box(M.steel, 0.1, ROOF - FLOOR, 0.09, x, (ROOF + FLOOR) / 2, s * 1.22);
    for (const x of [REAR + 4.6, REAR + 9.1]) t.box(M.steel, 0.07, ROOF - FLOOR, 0.05, x, (ROOF + FLOOR) / 2, s * 1.19);
    for (const y of [0.55, 0.82]) t.box(M.steel, 2.9, 0.1, 0.03, -4.2, y, s * 1.2);
    for (let x = REAR + 0.8; x < FRONT; x += 2.05) t.box(M.amber, 0.09, 0.035, 0.02, x, FLOOR - 0.09, s * 1.282);
    t.box(M.dark, 0.12, 0.85, 0.12, -2.55, 0.68, s * 0.75).box(M.dark, 0.3, 0.05, 0.3, -2.55, 0.25, s * 0.75);
    t.box(M.tail, 0.03, 0.12, 0.5, REAR - 0.015, 0.86, s * 0.92, 0.01).box(M.amber, 0.03, 0.12, 0.1, REAR - 0.015, 0.86, s * 0.58);
    t.box(M.dark, 0.05, 0.4, 0.42, REAR + 0.45, 0.62, s * 1.0);
    for (const x of AXLES) t.add(M.dark, new T.TorusGeometry(0.61, 0.035, 8, 24, Math.PI * 0.8).rotateZ(Math.PI * 0.1).scale(1, 1, 4.2).translate(x, WHEEL_R, s * 1.05));
  }
  t.box(M.dark, 0.08, 0.24, 2.46, REAR + 0.02, 0.86, 0).box(M.steel, 0.1, 0.1, 2.3, REAR + 0.1, 0.5, 0);
  for (const x of AXLES) t.cyl(M.dark, 0.075, 2.0, x, WHEEL_R, 0, 'z', 12);
  trailer.add(t.build());
  for (const x of AXLES) for (const s of [-1, 1]) wheel(trailer, x, s * 1.05, s);

  const tex = curtainTexture();
  const near = new Curtain(tex, 1), far = new Curtain(null, -1, true);
  far.mesh.material.color.set(0x8d8481);
  trailer.add(near.mesh, far.mesh);

  // Portes arrière
  const doors = [-1, 1].map((s) => {
    const g = new T.Group(), d = new Bag();
    d.box(M.white, 0.05, ROOF - FLOOR - 0.08, 1.2, 0, (ROOF + FLOOR) / 2, -s * 0.61, 0.01);
    for (const z of [0.35, 0.95]) d.cyl(M.steel, 0.018, ROOF - FLOOR - 0.15, -0.045, (ROOF + FLOOR) / 2, -s * z, 'y', 10);
    g.add(d.build()); g.position.set(REAR - 0.03, 0, s * 1.23); trailer.add(g); return { g, s };
  });
  const setDoors = (open) => doors.forEach(({ g, s }) => { g.rotation.y = s * open * Math.PI * 0.985; g.position.z = s * (1.23 + open * 0.08); });
  const lt2 = new T.Group(); trailer.add(lt2); badge(1.9, REAR - 0.075, 2.9, 0, -Math.PI / 2, lt2);
  lt2.children[0].material.color.set(0x5a1f2d);

  // Lumière de chargement et marchandises
  const lamp = new T.PointLight(0xffd9ae, 5, 9, 1.4); lamp.position.set(-4.5, 3.3, 0.9); trailer.add(lamp);
  const lamp2 = lamp.clone(); lamp2.position.x = -9; trailer.add(lamp2);

  const COUNT = 22, slots = [];
  for (let i = 0; i < COUNT; i++) slots.push({ kind: [0, 1, 0, 2, 1, 1, 0, 2, 0, 1, 2][Math.floor(i / 2) % 11], row: Math.floor(i / 2), z: i % 2 ? 0.62 : -0.62 });
  const inst = kinds.map((parts, k) => { const n = slots.filter((s) => s.kind === k).length; return parts.map(({ mat, geo }) => { const m = new T.InstancedMesh(geo, mat, n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; trailer.add(m); return m; }); });
  const mtx = new T.Matrix4();
  const load = (t01) => {
    const c = [0, 0, 0];
    for (const s of slots) {
      const k = T.MathUtils.clamp((t01 * 1.0 - s.row * 0.075) / 0.26, 0, 1), e = 1 - Math.pow(1 - k, 3);
      const x = FRONT - 0.75 - s.row * 1.215 - (1 - e) * (16 + s.row * 1.1);
      mtx.makeTranslation(x, FLOOR + 0.005, s.z);
      const j = c[s.kind]++;
      for (const m of inst[s.kind]) { m.setMatrixAt(j, mtx); m.instanceMatrix.needsUpdate = true; }
    }
  };
  load(0);
  const spin = (d) => { for (const w of wheels) w.spin.rotation.z = -w.side * d / WHEEL_R; };
  const redraw = () => { tex.userData.redraw(); lt.userData.redraw(); tpl.children.forEach((m) => m.material.map && m.material.map.userData.redraw()); };
  return { root, tractor, trailer, curtain: near, setDoors, load, spin, lamps: [lamp, lamp2], redraw };
}
