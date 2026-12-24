import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
const Q = new URLSearchParams(location.search), W = +(Q.get('w') || 1920), H = +(Q.get('h') || 1080), WIDE = W > H, V = (x, y, z) => new THREE.Vector3(x, y, z);
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd();
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const back = x => { x = clamp(x); const c = 2.2; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.05).texture; scene.environmentIntensity = .42;
const cam = new THREE.PerspectiveCamera(34, W / H, .1, 80);
const hemi = new THREE.HemisphereLight('#cfeaff', '#9fd46a', 1.0); scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff0d2', 2.7); sun.position.set(-4, 8, 6); sun.castShadow = true;
Object.assign(sun.shadow.camera, { left: WIDE ? -7 : -5, right: WIDE ? 7 : 5, top: 6, bottom: -4, near: 1, far: 22 }); sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.bias = -.0004; sun.shadow.normalBias = .03; scene.add(sun);
const rim = new THREE.DirectionalLight('#ffd0ee', 1.3); rim.position.set(5, 4, -5); scene.add(rim);

const mat = (c, r = .42, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...o });
const SPH = new THREE.SphereGeometry(1, 40, 28);
function ball(c, x, y, z, sx, sy = sx, sz = sx, r = .42) { const m = new THREE.Mesh(SPH, c.isMaterial ? c : mat(c, r)); m.position.set(x, y, z); m.scale.set(sx, sy, sz); m.castShadow = m.receiveShadow = true; return m; }
function canv(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }

// ground height at (x,z): stand characters on it
const gh = (x, z) => -.012 * (x * x) - .02 * Math.min(0, z + 2) ** 2;
const THEMES = {
  day: { sky: ['#3fb4f5', '#a9e4fb', '#fdf3cf'], hillA: ['#a9e07a', '#79c653'], hillB: ['#9bdb70', '#6dbf4c'], hillC: ['#8fd45f', '#74c44a'], ground: '#6fc244', hue: [.26, .305], light: [.36, .5], sat: [.55, .7], rainbow: true, sun: '#fff0d2', sunI: 2.7, hemi: '#cfeaff', hemiI: 1 },
  sunset: { sky: ['#ff8f6b', '#ffc27a', '#fff0b8'], hillA: ['#c9d86a', '#9fbf4e'], hillB: ['#bccf62', '#8fb349'], hillC: ['#a9cc58', '#86b745'], ground: '#84b944', hue: [.2, .27], light: [.38, .52], sat: [.5, .68], sun: '#ffd09a', sunI: 2.8, hemi: '#ffe0c4', hemiI: 1 },
  night: { sky: ['#1c2a78', '#4454b8', '#8f8ae0'], hillA: ['#4a86a8', '#35688f'], hillB: ['#427a9f', '#2f5d85'], hillC: ['#3f8a86', '#2f716f'], ground: '#3d8f78', hue: [.38, .46], light: [.28, .42], sat: [.35, .5], stars: true, sun: '#cfd9ff', sunI: 2.3, hemi: '#a9b8ff', hemiI: 1.1 },
  snow: { sky: ['#6fc0f2', '#bfe6fa', '#ffffff'], hillA: ['#ffffff', '#dcecf8'], hillB: ['#f6fbff', '#d2e6f5'], hillC: ['#ffffff', '#e2f0fa'], ground: '#eaf4fb', hue: [.55, .58], light: [.84, .95], sat: [.2, .4], sun: '#fff6e6', sunI: 2.2, hemi: '#dcefff', hemiI: .9 },
};
// a theme may also have frost: true (snowy background trees) and tufts: n (grass blades, 5200 if left out; 1 = smooth snow)
// call once: sky, hills, trees, ground, grass, flowers. clear = radius kept free of grass at the centre
function meadow(theme = 'day', { clear = 1.12, flowers = WIDE ? 110 : 60 } = {}) { const T = typeof theme === 'string' ? THEMES[theme] : theme, X = WIDE ? 1.9 : 1; sun.color.set(T.sun); sun.intensity = T.sunI; hemi.color.set(T.hemi); hemi.intensity = T.hemiI;
{
  const CW = WIDE ? 3400 : 1400, off = (CW - 1400) / 2; const t = canv(CW, 1600, (g, w, h) => { g.translate(off, 0);
    g.filter = 'none'; let k = g.createLinearGradient(0, 0, 0, h * .72); k.addColorStop(0, T.sky[0]); k.addColorStop(.6, T.sky[1]); k.addColorStop(1, T.sky[2]); g.fillStyle = k; g.fillRect(-off, 0, w, h);
    g.filter = 'blur(9px)';
    const puff = (x, y, s) => { for (const [a, b, r] of [[-70, 8, 46], [-25, -22, 62], [38, -12, 54], [84, 12, 38], [5, 16, 56]]) { const q = g.createRadialGradient(x + a * s - 15 * s, y + b * s - 20 * s, 2, x + a * s, y + b * s, r * s); q.addColorStop(0, '#fff'); q.addColorStop(1, '#e8f6ff'); g.fillStyle = q; g.beginPath(); g.arc(x + a * s, y + b * s, r * s, 0, 7); g.fill(); } };
    if (T.stars) { g.filter = 'blur(2px)'; g.fillStyle = '#fff8d0'; for (let i = 0; i < 130; i++) { g.beginPath(); g.arc(rr(-off, w - off), rr(0, 950), rr(2, 6), 0, 7); g.fill(); } g.beginPath(); g.arc(980, 640, 85, 0, 7); g.fill(); g.filter = 'blur(9px)'; g.globalAlpha = .3; }
    if (WIDE) { puff(-760, 700, 1.1); puff(2200, 640, 1.1); puff(-230, 640, 1.1); puff(1620, 700, 1.2); puff(90, 860, .7); puff(1330, 850, .6); }
    puff(330, 330, 1.25); puff(1060, 210, 1.05); puff(980, 560, .8); puff(480, 640, .6);
    g.globalAlpha = 1; if (T.rainbow) { const cols = ['#ff6b6b', '#ff9f43', '#ffe14d', '#59d67a', '#4db5ff', '#a778ff']; g.globalAlpha = .55; g.lineWidth = 24; cols.forEach((c, i) => { g.strokeStyle = c; g.beginPath(); g.arc(700, 1120, 560 - i * 23, Math.PI, 0); g.stroke(); }); g.globalAlpha = 1; }
    const hill = (x, y, rx, ry, a, b) => { const q = g.createLinearGradient(0, y - ry, 0, y); q.addColorStop(0, a); q.addColorStop(1, b); g.fillStyle = q; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill(); };
    hill(250, 1250, 620, 330, ...T.hillA); hill(1180, 1270, 600, 390, ...T.hillB);
    const tree = (x, y, s, a, b) => { if (T.frost) { b = a === '#ffc1dc' ? '#a9cfe8' : '#6fb7ab'; a = '#ffffff'; } g.fillStyle = '#a9713f'; g.fillRect(x - 13 * s, y - 80 * s, 26 * s, 100 * s); for (const [p, q, r] of [[-48, -120, 56], [48, -120, 56], [0, -180, 66], [0, -110, 60]]) { const u = g.createRadialGradient(x + (p - 18) * s, y + (q - 24) * s, 4, x + p * s, y + q * s, r * s); u.addColorStop(0, a); u.addColorStop(1, b); g.fillStyle = u; g.beginPath(); g.arc(x + p * s, y + q * s, r * s, 0, 7); g.fill(); } };
    tree(300, 1010, 1.2, '#8fe07a', '#3fa552'); tree(1130, 980, 1.45, '#ffc1dc', '#f47fb0'); tree(500, 1040, .8, '#b6ea73', '#5fb747'); tree(930, 1030, .85, '#8fe07a', '#3fa552');
    if (WIDE) { hill(-600, 1270, 700, 330, ...T.hillB); hill(2050, 1270, 700, 340, ...T.hillA); tree(-520, 1060, 1, '#8fe07a', '#3fa552'); tree(-800, 1080, 1.3, '#ffc1dc', '#f47fb0'); tree(2010, 1060, 1.1, '#ffc1dc', '#f47fb0'); tree(-250, 1080, 1.35, '#ffc1dc', '#f47fb0'); tree(-20, 1060, .9, '#b6ea73', '#5fb747'); tree(1500, 1080, 1.0, '#8fe07a', '#3fa552'); tree(1730, 1100, 1.3, '#b6ea73', '#5fb747'); } hill(700, 1420, WIDE ? 2300 : 1200, 390, ...T.hillC);
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(19 * CW / 1400, 21.7), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); m.position.set(0, 4.2, -13); scene.add(m);
}
// ---------- meadow
{
  const g = new THREE.PlaneGeometry(44, 20, 90, 50); g.rotateX(-Math.PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, gh(p.getX(i), p.getZ(i))); g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat(T.ground, .95)); m.position.z = 0; m.receiveShadow = true; scene.add(m);
  const b = new THREE.ConeGeometry(.032, .26, 4, 3); { const q = b.attributes.position; for (let i = 0; i < q.count; i++) { const y = q.getY(i) + .13; q.setX(i, q.getX(i) + y * y * 1.3); q.setY(i, y); } b.computeVertexNormals(); }
  const N = Math.round((T.tufts ?? 5200) * X), im = new THREE.InstancedMesh(b, mat('#ffffff', .8), N), o = new THREE.Object3D(), c = new THREE.Color(); let n = 0;
  while (n < N) { const z = rr(-6.5, 3.6), x = rr(-1, 1) * (2.6 + (4 - z) * .32) * X; if (Math.hypot(x, z) < clear) { continue; } o.position.set(x, gh(x, z) - .01, z); o.rotation.set(0, rr(0, 6.3), rr(-.15, .15)); const s = rr(.55, 1.15); o.scale.set(s, s * rr(.8, 1.25), s); o.updateMatrix(); im.setMatrixAt(n, o.matrix); im.setColorAt(n, c.setHSL(rr(...T.hue), rr(...T.sat), rr(...T.light))); n++; }
  im.receiveShadow = true; scene.add(im);
  const pet = new THREE.SphereGeometry(.055, 10, 8); const parts = []; for (let i = 0; i < 6; i++) { const q = pet.clone(); q.scale(1, .45, 1); q.translate(Math.cos(i * 1.047) * .075, 0, Math.sin(i * 1.047) * .075); parts.push(q); } const fg = mergeGeometries(parts);
  const fl = new THREE.InstancedMesh(fg, mat('#fff', .6), flowers), ce = new THREE.InstancedMesh(pet, mat('#ffc928', .5), flowers);
  for (let i = 0; i < flowers; i++) { let x, z; do { z = rr(-5, 2.6); x = rr(-1, 1) * (2.4 + (4 - z) * .3) * X; } while (Math.hypot(x, z) < clear + .58); o.position.set(x, gh(x, z) + rr(.2, .3), z); o.rotation.set(rr(.3, .8), 0, rr(-.3, .3)); o.scale.setScalar(rr(.8, 1.3)); o.updateMatrix(); fl.setMatrixAt(i, o.matrix); fl.setColorAt(i, c.set(['#ffffff', '#ff8fc0', '#ffe066', '#c9a2ff', '#ff8a70'][i % 5])); o.translateY(.025); o.updateMatrix(); ce.setMatrixAt(i, o.matrix); }
  fl.castShadow = true; scene.add(fl, ce);
}
}
// ---------- nest of twigs, radius about 1, at the origin
function nest() {
  const parts = [], q = new THREE.Object3D(), cg = new THREE.CylinderGeometry(.034, .024, 1, 6), cs = [[], [], []];
  for (let i = 0; i < 330; i++) { const a = rr(0, 6.283), lay = rnd(), R = .74 + .26 * lay + rr(-.05, .05), y = .05 + .36 * lay * rr(.6, 1); q.position.set(Math.cos(a) * R, y, Math.sin(a) * R); q.rotation.set(0, 0, 0); q.lookAt(q.position.x - Math.sin(a), y + rr(-.22, .22), q.position.z + Math.cos(a)); q.rotateY(rr(-.3, .3)); q.rotateX(Math.PI / 2); q.scale.set(1, rr(.45, .85), 1); q.updateMatrix(); const g = cg.clone(); g.applyMatrix4(q.matrix); cs[i % 3].push(g); }
  ['#c98f4e', '#b0753a', '#e2b36c'].forEach((c, i) => { const m = new THREE.Mesh(mergeGeometries(cs[i]), mat(c, .8)); m.castShadow = m.receiveShadow = true; scene.add(m); });
  const base = new THREE.Mesh(new THREE.TorusGeometry(.84, .19, 14, 50), mat('#8f5c2c', .95)); base.rotation.x = Math.PI / 2; base.position.y = .14; base.receiveShadow = true; scene.add(base);
  const fl = ball('#7a4d25', 0, .02, 0, .85, .08, .85, .95); scene.add(fl);
}
// ---------- egg
const TH = 72, zig = th => .06 + .115 * (2 * Math.abs(((th / 6.28319 * 9) % 1 + 1) % 1 - .5) * 2 - 1) + .03 * Math.sin(th * 3 + 1);
const EH = 1.0, eggPt = (y, th, k = 1) => { const u = clamp(y / EH, -1, 1); const r = .77 * Math.sqrt(Math.max(0, 1 - u * u)) * (1 - .16 * u) * k; return V(Math.sin(th) * r, y * k, Math.cos(th) * r); };
function half(top, k = 1) {
  const pos = [], nor = [], uv = [], idx = [], M = 26;
  for (let j = 0; j <= M; j++) for (let i = 0; i <= TH * 2; i++) {
    const th = i / (TH * 2) * 6.28319 - Math.PI, z = zig(th); const f = Math.sin(j / M * Math.PI / 2), y = top ? lerp(z, EH, f) : lerp(z, -EH, f); const p = eggPt(y, th, k); pos.push(p.x, p.y, p.z);
    const u = clamp(y / EH, -.9999, .9999), s = Math.sqrt(1 - u * u), dr = .77 * (-u / s * (1 - .16 * u) - .16 * s) / EH, l = Math.hypot(1, dr); nor.push(Math.sin(th) / l, -dr / l, Math.cos(th) / l); uv.push(i / (TH * 2), y / EH * .5 + .5);
  }
  const S = TH * 2 + 1; for (let j = 0; j < M; j++) for (let i = 0; i < S - 1; i++) { const a = j * S + i, b = a + 1, c = a + S, d = c + 1; top ? idx.push(a, b, d, a, d, c) : idx.push(a, d, b, a, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return g;
}
const gT = half(true), gB = half(false), gTi = half(true, .965), gBi = half(false, .965);
const crackG = new THREE.TubeGeometry(new (class extends THREE.Curve { getPoint(t) { const th = (t - .5) * 6.28; return eggPt(zig(th), th, 1.002); } })(), 300, .017, 6, false);
function eggTex(base, dot, many) {
  return canv(2048, 1024, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h); const rows = [[-.62, 5, .15], [-.22, 7, .17], [.2, 7, .16], [.58, 5, .14], [.86, 3, .1]]; let n = 0;
    rows.forEach(([y, c, r], ri) => { for (let i = 0; i < c; i++) { const x = ((i + (ri % 2) * .5) / c + .02) % 1, rad = Math.sqrt(1 - y * y) * .77; g.fillStyle = many ? many[n++ % many.length] : dot; for (const o of [-1, 0, 1]) { g.beginPath(); g.ellipse((x + o) * w, (.5 - y * .5) * h, r / (6.283 * rad) * w, r * .5 * h * Math.max(.45, Math.sqrt(1 - y * y)), 0, 0, 7); g.fill(); } } });
  });
}
function makeEgg(base, dot, many) {
  const g = new THREE.Group(), body = new THREE.Group(), top = new THREE.Group(), bot = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ map: eggTex(base, dot, many), roughness: .26 }), inn = mat('#fff3dc', .7, { side: THREE.BackSide });
  const mk = (ge, ma) => { const q = new THREE.Mesh(ge, ma); q.castShadow = q.receiveShadow = true; return q; };
  top.add(mk(gT, m), mk(gTi, inn)); bot.add(mk(gB, m), mk(gBi, inn)); const cg = crackG.clone(); const crack = new THREE.Mesh(cg, mat('#4a2c22', .9)); body.add(top, bot, crack); body.position.y = 1.0; g.add(body); g.userData = { body, top, bot, crack }; scene.add(g); return g;
}
// ---------- characters
const irisTex = (c1, c2) => canv(512, 256, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); const x = w * .25, y = h * .5; const el = (r, f) => { g.fillStyle = f; g.beginPath(); g.ellipse(x, y, r, r, 0, 0, 7); g.fill(); }; el(56, c2); const q = g.createRadialGradient(x, y + 26, 4, x, y, 52); q.addColorStop(0, c1); q.addColorStop(1, c2); el(50, q); el(33, '#15101c'); });
const EYE = new THREE.SphereGeometry(1, 40, 30), LID = new THREE.SphereGeometry(1.045, 36, 18, 0, 6.2832, 0, Math.PI / 2);
function eye(x, y, z, r, iris, skin, yaw) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = yaw; const b = new THREE.Mesh(EYE, new THREE.MeshStandardMaterial({ map: iris, roughness: .08 })); b.scale.setScalar(r); b.castShadow = false; const ro = new THREE.Group(); ro.add(b); g.add(ro);
  const hl = new THREE.Mesh(SPH, new THREE.MeshBasicMaterial({ color: '#fff' })); hl.position.set(-r * .24, r * .3, r * .93); hl.scale.set(r * .17, r * .17, r * .05); const h2 = hl.clone(); h2.position.set(r * .24, -r * .24, r * .95); h2.scale.multiplyScalar(.5); g.add(hl, h2);
  const lid = new THREE.Mesh(LID, mat(skin, .45, { side: THREE.DoubleSide })); lid.scale.setScalar(r); g.add(lid); return { g, ro, lid };
}
// flat shape draped on an ellipsoid (c = centre, s = radii)
function decal(shape, c, s, off, m, seg = 24) {
  let g = new THREE.ShapeGeometry(shape, seg); const p = g.attributes.position, a = [], ix = g.index.array; // subdivide so it bends
  let tris = []; for (let i = 0; i < ix.length; i += 3) tris.push([0, 1, 2].map(k => [p.getX(ix[i + k]), p.getY(ix[i + k])]));
  for (let it = 0; it < 3; it++) { const n = []; for (const [A, B, C] of tris) { const md = (P, Q) => [(P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2], ab = md(A, B), bc = md(B, C), ca = md(C, A); n.push([A, ab, ca], [ab, B, bc], [ca, bc, C], [ab, bc, ca]); } tris = n; }
  const nn = []; for (const t of tris) for (const [x, y] of t) { const X = (x - c[0]) / s[0], Y = (y - c[1]) / s[1], Z = Math.sqrt(Math.max(.0004, 1 - X * X - Y * Y)); const n = V(X / s[0], Y / s[1], Z / s[2]).normalize(); a.push(x + n.x * off, y + n.y * off, c[2] + Z * s[2] + n.z * off); nn.push(n.x, n.y, n.z); }
  g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); const me = new THREE.Mesh(g, m); me.receiveShadow = true; return me;
}
const ell = (x, y, rx, ry) => { const s = new THREE.Shape(); s.absellipse(x, y, rx, ry, 0, Math.PI * 2); return s; };
const smile = (x, y, w, h) => { const s = new THREE.Shape(); s.moveTo(x - w, y + h * .22); s.quadraticCurveTo(x, y - h * .12, x + w, y + h * .22); s.bezierCurveTo(x + w * .95, y - h * 1.15, x - w * .95, y - h * 1.15, x - w, y + h * .22); return s; };
function mouth(head, c, s, x, y, w, h) { // three openings, swapped by loudness
  return [.42, .8, 1.15].map((k, i) => { const g = new THREE.Group(); g.add(decal(smile(x, y, w * (1.06 - i * .05), h * k), c, s, .006, mat('#7c1f33', .5))); const t = decal(ell(x, y - h * k * .56, w * .5, h * k * .24), c, s, .022, mat('#ff7d8c', .4)); g.add(t); head.add(g); g.visible = i == 0; return g; });
}
function beak(head, y, z, w, col) { const up = ball(col, 0, y + .035, z, w, w * .42, w * .95, .3), lo = new THREE.Group(); lo.position.set(0, y - .005, z - .05); const l = ball(col, 0, -.03, .04, w * .8, w * .26, w * .8, .3), t = ball('#c9343f', 0, .012, .05, w * .66, w * .16, w * .68, .4); lo.add(l, t); head.add(up, lo); return lo; }
function rig(spec) {
  const root = new THREE.Group(), body = new THREE.Group(), head = new THREE.Group(); root.add(body); body.add(head); const u = { root, body, head, eyes: [], arms: [], mouth: null, beak: null, tail: null }; spec(u); scene.add(root);
  root.traverse(o => { if (o.isMesh && o.material.color && o.geometry === SPH) o.castShadow = true; }); return u;
}
const arm = (u, side, x, y, z, m, len, wid, extra) => { const p = new THREE.Group(); p.position.set(x * side, y, z); const b = ball(m, 0, -len * .8, 0, wid, len, wid * .62); p.add(b); if (extra) extra(p, len); u.body.add(p); u.arms.push({ p, side }); };
const eyesOn = (u, x, y, z, r, tex, skin, yaw = .2) => { for (const s of [-1, 1]) { const e = eye(x * s, y, z, r, tex, skin, yaw * s); u.head.add(e.g); u.eyes.push(e); } };
const cheeks = (u, c, s, x, y, col, r = .1) => { for (const k of [-1, 1]) u.head.add(decal(ell(x * k, y, r, r * .72), c, s, .005, mat(col, .6, { emissive: col, emissiveIntensity: .38 }))); };
const feet = (u, col, x = .2, z = .2) => { for (const s of [-1, 1]) u.body.add(ball(col, x * s, .06, z, .15, .075, .2, .4)); };

const chick = () => rig(u => {
  const y1 = '#ffe02a', c = [0, 0, 0], s = [.6, .56, .55]; const M = mat(y1, .55); u.head.position.y = .98; u.body.add(ball(M, 0, .43, 0, .5, .42, .46)); u.body.add(ball('#fff0a0', 0, .4, .1, .38, .33, .39, .6));
  u.head.add(ball(M, 0, 0, 0, ...s)); for (const [x, r, h] of [[-.09, .45, .17], [0, 0, .23], [.09, -.45, .17]]) { const f = ball(M, x, .58, 0, .06, h, .06); f.rotation.z = r; u.head.add(f); }
  eyesOn(u, .235, .06, .4, .175, irisTex('#7a4a22', '#3a1f10'), y1); u.beak = beak(u.head, -.13, .56, .135, '#ff8b1f'); cheeks(u, c, s, .4, -.17, '#ff9f6b'); for (const k of [-1, 1]) arm(u, k, .44, .62, .02, M, .24, .15); feet(u, '#ff8b1f');
});
const turtle = () => rig(u => {
  const g1 = '#6fd36a', c = [0, 0, 0], s = [.6, .55, .54], M = mat(g1, .4); u.head.position.y = .98; u.body.add(ball(M, 0, .42, .02, .42, .4, .36)); u.body.add(ball('#ffe9a8', 0, .42, .1, .34, .33, .33, .5));
  const sh = ball('#1fa38f', 0, .5, -.17, .6, .56, .42, .3); u.body.add(sh); const rimS = new THREE.Mesh(new THREE.TorusGeometry(.53, .07, 14, 44), mat('#ffc45c', .4)); rimS.position.set(0, .5, -.08); rimS.scale.y = .95; rimS.castShadow = true; u.body.add(rimS);
  u.head.add(ball(M, 0, 0, 0, ...s)); for (const [x, y, r] of [[-.16, .47, .07], [.05, .52, .085], [.24, .44, .06]]) u.head.add(ball('#49b552', x, y, .12, r, r * .5, r, .4));
  eyesOn(u, .24, .1, .38, .185, irisTex('#ffb03a', '#a34d10'), g1); u.mouth = mouth(u.head, c, s, 0, -.17, .19, .19); cheeks(u, c, s, .42, -.12, '#ff9d8a'); for (const k of [-1, 1]) arm(u, k, .4, .58, .08, M, .2, .13); feet(u, M, .24, .18);
});
const penguin = () => rig(u => {
  const b1 = '#3978e6', c = [0, 0, 0], s = [.6, .55, .54], M = mat(b1, .4); u.head.position.y = 1.0; u.body.add(ball(M, 0, .45, 0, .48, .46, .42)); u.body.add(ball('#ffffff', 0, .41, .09, .39, .39, .37, .5)); u.head.add(ball(M, 0, 0, 0, ...s));
  const f = new THREE.Shape(); f.moveTo(0, .2); f.bezierCurveTo(.12, .4, .5, .36, .47, .02); f.bezierCurveTo(.44, -.3, .2, -.4, 0, -.4); f.bezierCurveTo(-.2, -.4, -.44, -.3, -.47, .02); f.bezierCurveTo(-.5, .36, -.12, .4, 0, .2); u.head.add(decal(f, c, s, .006, mat('#ffffff', .5)));
  for (const [x, r] of [[-.05, .5], [.06, -.3]]) { const t = ball(M, x, .58, -.02, .045, .15, .045); t.rotation.z = r; u.head.add(t); }
  eyesOn(u, .225, .06, .4, .17, irisTex('#4fc3ff', '#123f8c'), '#eaf1ff'); u.beak = beak(u.head, -.12, .55, .115, '#ffa726'); cheeks(u, c, [.606, .556, .546], .36, -.17, '#ffb3c4'); for (const k of [-1, 1]) arm(u, k, .44, .7, 0, M, .29, .13); feet(u, '#ffa726');
});
const dino = () => rig(u => {
  const p1 = '#ff7fae', c = [0, 0, 0], s = [.6, .55, .54], M = mat(p1, .4); u.head.position.y = 1.0; u.body.add(ball(M, 0, .44, 0, .46, .45, .41)); u.body.add(ball('#ffe3c4', 0, .41, .1, .35, .37, .35, .5)); u.head.add(ball(M, 0, 0, 0, ...s)); const sn = [0, -.17, .3], sr = [.37, .25, .34]; u.head.add(ball(M, ...sn, ...sr));
  for (const k of [-1, 1]) u.head.add(ball('#c8447a', .1 * k, -.04, .585, .026, .034, .02));
  for (let i = 0; i < 6; i++) { const a = .55 - i * .42, q = new THREE.Mesh(new THREE.ConeGeometry(.12 - Math.abs(i - 1) * .008, .26, 16), mat('#ffd23e', .35)); q.position.set(0, Math.cos(a) * .6, Math.sin(a) * .56); q.rotation.x = a; q.castShadow = true; u.head.add(q); }
  const tl = new THREE.Group(); tl.position.set(0, .3, -.3); for (let i = 0; i < 6; i++) { const r = .23 - i * .033; tl.add(ball(M, .1 * i, .02 * i * i, -.13 * i, r, r, r)); } u.body.add(tl); u.tail = tl;
  eyesOn(u, .25, .13, .37, .18, irisTex('#8be04e', '#24702a'), p1); u.mouth = mouth(u.head, sn, sr, 0, -.2, .17, .13); cheeks(u, c, s, .45, -.08, '#ff4f87', .085); for (const k of [-1, 1]) arm(u, k, .4, .64, .1, M, .19, .115); feet(u, M);
});

const owl = () => rig(u => {
  const p1 = '#a77bf0', c = [0, 0, 0], s = [.6, .55, .54], M = mat(p1, .45); u.head.position.y = .98; u.body.add(ball(M, 0, .44, 0, .49, .46, .43)); u.body.add(ball('#f3e6ff', 0, .41, .09, .38, .38, .37, .55)); u.head.add(ball(M, 0, 0, 0, ...s));
  for (const k of [-1, 1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(.13, .34, 18), M); e.position.set(.36 * k, .5, 0); e.rotation.z = -.45 * k; e.castShadow = true; u.head.add(e); u.head.add(decal(ell(.235 * k, .05, .27, .28), c, s, .006, mat('#f3e6ff', .55))); }
  eyesOn(u, .235, .06, .39, .19, irisTex('#ffcf3f', '#b8650c'), p1); u.beak = beak(u.head, -.13, .55, .1, '#ffab2e'); cheeks(u, c, [.608, .558, .548], .42, -.19, '#ff9fd0', .085); for (const k of [-1, 1]) arm(u, k, .44, .68, 0, M, .28, .17); feet(u, '#ffab2e');
});
// ---------- confetti burst: const c = confetti(); every frame c.at(secondsSincePop, x, y, z)
function confetti(CN = 90) {
  const conf = new THREE.InstancedMesh(new THREE.SphereGeometry(.05, 10, 8), mat('#fff', .4), CN), cd = [], c = new THREE.Color(), o3 = new THREE.Object3D();
  for (let i = 0; i < CN; i++) { const a = rr(0, 6.28), v = rr(.8, 2.7) * (WIDE ? 1.5 : 1); cd.push({ vx: Math.cos(a) * v, vz: Math.sin(a) * v * .6 + .3, vy: rr(3.2, 6.8), s: rr(.6, 1.5), f: rr(0, 9) }); conf.setColorAt(i, c.set(['#ff5f6d', '#ffd23e', '#3fc65a', '#2f8df5', '#a86bff', '#ffffff'][i % 6])); }
  conf.frustumCulled = false; scene.add(conf);
  return { mesh: conf, at(x, X = 0, Y = 1.5, Z = 0) { conf.visible = x >= 0 && x < 1.7; if (!conf.visible) return; cd.forEach((c, i) => { o3.position.set(X + c.vx * x, Y + c.vy * x - 4.9 * x * x, Z + c.vz * x); const s = c.s * clamp(x / .06) * (1 - ss(1.2, 1.7, x)); o3.scale.set(s, s * (.5 + .5 * Math.abs(Math.sin(x * 9 + c.f))), s); o3.rotation.set(x * 5 + c.f, c.f, 0); o3.updateMatrix(); conf.setMatrixAt(i, o3.matrix); }); conf.instanceMatrix.needsUpdate = true; } };
}
const p01 = (x, d) => clamp(x / d);
// ---------- surprise egg, 4-bar routine: st = seconds since it drops in. Bars 1-2 wobble, bar 3 crack/crack/pop (pop at st = 5), then the open shell stays.
function playEgg(g, st, size = 1) {
  g.visible = st >= 0; if (st < 0) return; const { top, crack, bot } = g.userData, eb = st / B, fall = clamp(st / .2), land = st - .2;
  const im = land > 0 ? Math.exp(-land * 7) * Math.cos(land * 26) : -.25; let sy = 1 - .2 * im, wob = 0, tw = 0, dx = 0;
  if (eb > .4 && eb < 8) wob = .24 * Math.sin(eb * Math.PI) * ss(.4, 1, eb) * (eb < 4 ? 1 : .55); if (eb >= 4 && eb < 8) { tw = .5 * Math.sin(eb * Math.PI / 2); sy += .05 * Math.sin(eb * 2 * Math.PI); }
  if (eb >= 8 && eb < 10) { const p = eb % 1; dx = .05 * Math.sin(st * 70) * Math.exp(-p * 3.2); sy -= .1 * Math.exp(-p * 7); if (eb > 9.6) sy -= .16 * ss(9.6, 10, eb); }
  g.position.set(dx + .55 * wob, .16 + (1 - fall * fall) * 4, 0); g.scale.set(size / Math.sqrt(sy), size * sy, size / Math.sqrt(sy)); g.rotation.set(0, tw, -wob);
  crack.visible = eb >= 8 && eb < 10; if (crack.visible) { const n = crack.geometry.index.count, f = eb < 9 ? .17 * back(p01(eb - 8, .3)) : lerp(.17, .5, clamp((eb - 9) / .25)); crack.geometry.setDrawRange(Math.floor(n * (.5 - f) / 36) * 36, Math.floor(n * 2 * f / 36) * 36); }
  bot.visible = true; top.visible = true; top.position.set(0, 0, 0); top.rotation.set(0, 0, 0);
  if (eb >= 10) { const x = st - 5; top.position.set(1.5 * x, 5.6 * x - 5 * x * x + .1, -1.6 * x); top.rotation.set(-5 * x, 0, -6 * x); top.visible = x < 1.6 && top.position.y > -.9; g.position.x = 0; g.rotation.z = .04 * Math.sin(st * Math.PI * 2); }
}
// the baby springing up inside the open shell: x = seconds since the pop
function hatch(u, x) { const up = back(x / .32); u.root.visible = true; u.root.position.set(0, lerp(-.1, .56, clamp(up, 0, 1.25)) + Math.max(0, Math.sin(clamp(x / .5) * Math.PI)) * .45, 0); u.root.scale.setScalar(clamp(.55 + .45 * up, .5, 1.1)); }
// jump from a to b ([x,y,z]) while k goes 0..1, with a spin
function hopTo(u, a, b, k, h = 1.3) { u.root.visible = true; u.root.position.set(lerp(a[0], b[0], k), lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * h, lerp(a[2], b[2], k)); u.root.rotation.y = k < 1 ? k * 6.2832 : 0; }

// ---------- animation helpers (tempo is always 120 bpm: 1 beat = B = .5 s, 1 bar = 2 s)
const B = .5;
let LY = [];
const sung = t => { let o = 0; for (const l of LY) for (const w of l.words) { const x = t - w.t; if (x > -.03 && x < w.d) { const syl = Math.max(1, Math.round(w.d / .5)), p = ((x / w.d) * syl) % 1; o = Math.max(o, Math.sin(Math.PI * clamp(p * 1.05)) ** .6); } } return o; };
function pose(u, t, ph, mouthAmt, energy = 1) {
  const b = t / B + ph, hop = Math.abs(Math.sin(b * Math.PI)), sq = 1 - .1 * energy * (1 - hop) ** 3 + .03 * hop; u.body.position.y = .13 * hop * energy; u.body.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq)); u.body.rotation.z = .1 * energy * Math.sin(b * Math.PI); u.head.rotation.z = -.13 * energy * Math.sin(b * Math.PI + .5); u.head.rotation.x = .05 * Math.sin(b * 2 * Math.PI);
  u.arms.forEach(a => { a.p.rotation.z = a.side * (1.25 + .75 * energy * Math.sin(b * 2 * Math.PI + (a.side > 0 ? 0 : .6))); }); if (u.tail) u.tail.rotation.y = .4 * Math.sin(b * Math.PI);
  const bt = (t + ph * 1.7) % 2.7, bl = bt < .16 ? Math.sin(bt / .16 * Math.PI) : 0; u.eyes.forEach(e => { e.lid.rotation.x = lerp(-1.18, .12, bl); e.ro.rotation.y = .16 * Math.sin(t * .9 + ph); });
  if (u.beak) u.beak.rotation.x = .08 + .5 * mouthAmt; if (u.mouth) { const k = mouthAmt < .25 ? 0 : mouthAmt < .7 ? 1 : 2; u.mouth.forEach((m, i) => m.visible = i === k); }
}
const look = V(0, 0, 0);
function setCam(px, py, pz, lx, ly, lz) { cam.position.set(px, py, pz); look.set(lx, ly, lz); cam.lookAt(look); }

// ---------- lyric captions + the frame function
const out = document.createElement('canvas'); out.width = W; out.height = H; const g2 = out.getContext('2d', { alpha: false });
const RAIN = ['#ffd21f', '#5be36d', '#5fbcff', '#ff8fc3'], HI = { yellow: '#ffd21f', green: '#5be36d', blue: '#5fbcff', pink: '#ff8fc3', red: '#ff7070', orange: '#ffa63d', purple: '#c9a2ff', white: '#ffffff' };
function captions(t) {
  const L = LY.filter(l => t >= l.t - 1e-6 && t < l.t + l.d)[0]; if (!L) return; const F = s => `900 ${s}px Montserrat`, big = L.big, size = big ? (WIDE ? 200 : 230) : (WIDE ? 84 : 104), max = WIDE ? 1780 : 900; g2.font = F(size); g2.textBaseline = 'alphabetic'; g2.lineJoin = 'round';
  const rows = []; let row = [], x = 0; const sp = size * .27; for (const w of L.words) { const ww = g2.measureText(w.w).width; if (x + ww > max && row.length) { rows.push([row, x - sp]); row = []; x = 0; } row.push([w, x, ww]); x += ww + sp; } rows.push([row, x - sp]);
  const y0 = WIDE ? (big ? 260 : H - 70 - (rows.length - 1) * size * 1.12) : big ? 430 : rows.length > 1 ? 300 : 350; rows.forEach(([r, w], j) => { for (const [q, x, ww] of r) {
      const a = t - q.t, on = a >= -.02, pop = on ? 1 + .2 * Math.exp(-Math.max(a, 0) * 9) : 1, cx = W / 2 - w / 2 + x + ww / 2, cy = y0 + j * size * 1.12 - (on ? 14 * Math.exp(-Math.max(a, 0) * 7) : 0), key = q.w.toLowerCase().replace(/[!?,]/g, ''), fit = Math.min(1, max / ww);
      g2.save(); g2.translate(cx, cy); if (big) g2.rotate(-.06); g2.scale(pop * fit, pop * fit); g2.textAlign = 'center'; g2.strokeStyle = '#43207a'; g2.lineWidth = size * .24; g2.strokeText(q.w, 0, 0); g2.fillStyle = on ? (HI[key] || HI[L.color] || L.color || RAIN[r.findIndex(z => z[0] === q) % 4]) : '#ffffff'; g2.fillText(q.w, 0, 0); g2.restore(); } });
}
// call at the end of scene.js with your world(t) function
function start(world) {
  window.setup = async ly => { LY = ly; await document.fonts.load('900 100px Montserrat'); };
  window.frame = (t, q = .94) => { world(t); renderer.render(scene, cam); g2.drawImage(renderer.domElement, 0, 0); captions(t); return out.toDataURL('image/jpeg', q); };
  window.ready = 1;
}
export { THREE, W, H, WIDE, V, rnd, rr, clamp, lerp, ss, back, p01, renderer, scene, cam, sun, hemi, rim, mat, SPH, ball, canv, THEMES, meadow, gh, nest, makeEgg, playEgg, hatch, hopTo, irisTex, eye, decal, ell, smile, mouth, beak, rig, arm, eyesOn, cheeks, feet, chick, turtle, penguin, dino, owl, confetti, B, sung, pose, look, setCam, start };
