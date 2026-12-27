// Achoo, Little Cloud! Something tickles a little cloud's nose. Every sneeze brings new weather... who is hiding in her fluff?
import { THREE, WIDE, V, B, rnd, rr, clamp, lerp, ss, back, scene, sun, hemi, mat, SPH, ball, canv, THEMES, meadow, gh, irisTex, eye, decal, ell, mouth, rig, arm, eyesOn, cheeks, feet, confetti, sung, pose, setCam, start } from '../engine/kit.js';
const PI = Math.PI, sin = Math.sin, cos = Math.cos, abs = Math.abs, W = WIDE, on = (x, z, y = 0) => [x, gh(x, z) + y, z];
const mesh = (g, m, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(g, m); q.position.set(x, y, z); q.castShadow = q.receiveShadow = true; return q; };
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k)), hop = (t, f = 1) => abs(sin(t * PI * f)), inn = (t, a, b) => t >= a && t < b;
const show = (g, k) => { g.visible = k > .01; g.scale.setScalar(Math.max(.001, k)); };
meadow({ ...THEMES.day, sky: ['#4aa8f7', '#b9e8ff', '#ffeede'], rainbow: false }, { clear: 1.0, flowers: W ? 100 : 50 });
const HM = W ? [on(-2.2, .7), on(0, 1.15), on(2.2, .7)] : [on(-1.0, .7), on(0, 1.45), on(1.0, .7)], SC = W ? .84 : .64;
const PUD = W ? [[-2.2, .8, 1.0, .62], [0, 1.2, .95, .55], [2.2, .8, 1.0, .62]] : [[-1.0, .8, .62, .42], [0, 1.5, .62, .4], [1.0, .8, .62, .42]];
// no grass or flowers where the friends stand (puddles come here), and extra grass in front
{ const im = scene.children.filter(o => o.isInstancedMesh), M4 = new THREE.Matrix4(), zero = new THREE.Matrix4().makeScale(0, 0, 0);
  im.forEach(g => { for (let i = 0; i < g.count; i++) { g.getMatrixAt(i, M4); const x = M4.elements[12], z = M4.elements[14]; if (PUD.some(p => Math.hypot((x - p[0]) / (p[2] * .95), (z - p[1]) / (p[3] * .95)) < 1)) g.setMatrixAt(i, zero); } });
  const g = im[0], e = new THREE.InstancedMesh(g.geometry, g.material, g.count), c = new THREE.Color(); let n = 0; for (let i = 0; i < g.count; i++) { g.getMatrixAt(i, M4); const x = M4.elements[12] * 1.1, z = M4.elements[14] + 3.1; if (z < 3.5 || z > 5.6) continue; M4.elements[12] = x; M4.elements[13] = gh(x, z) - .01; M4.elements[14] = z; e.setMatrixAt(n, M4); g.getColorAt(i, c); e.setColorAt(n++, c); } e.count = n; e.receiveShadow = true; e.frustumCulled = false; scene.add(e); }
const WHITE = mat('#ffffff', .6), DARK = mat('#231820', .3);
const tint = new THREE.Mesh(new THREE.PlaneGeometry(60, 30), new THREE.MeshBasicMaterial({ color: '#7088b0', transparent: true, opacity: 0, toneMapped: false })); tint.position.set(0, 4, -12.6); scene.add(tint);
// ---------- windmill
const mill = new THREE.Group(), blades = new THREE.Group(); { const tw = mesh(new THREE.CylinderGeometry(.5, .8, 2.3, 28), mat('#fff3e0', .8), 0, 1.15, 0); mill.add(tw, mesh(new THREE.ConeGeometry(.72, .8, 28), mat('#ff6f6f', .5), 0, 2.68, 0), mesh(new THREE.CapsuleGeometry(.2, .35, 6, 16), mat('#7a4fc0', .6), 0, .35, .72), ball('#8fd8ff', 0, 1.35, .6, .15, .15, .06));
  ['#ff8fb8', '#ffd23e', '#6fd6c8', '#a78bff'].forEach((c, i) => { const g = new THREE.Group(), s = new THREE.Shape(); s.moveTo(-.04, .1); s.quadraticCurveTo(-.1, .9, .02, 1.25); s.quadraticCurveTo(.5, 1.15, .42, .75); s.quadraticCurveTo(.3, .4, .04, .1); g.add(mesh(new THREE.ExtrudeGeometry(s, { depth: .04, bevelEnabled: true, bevelSize: .02, bevelThickness: .02, bevelSegments: 2 }), mat(c, .5))); g.rotation.z = i * PI / 2; blades.add(g); }); blades.add(ball('#ffffff', 0, 0, .06, .13)); blades.position.set(0, 2.3, .85); mill.add(blades); mill.position.set(...(W ? on(4.9, -4.6, -.05) : on(-1.75, -4.6, -.05))); mill.rotation.y = W ? -.35 : .3; mill.scale.setScalar(W ? 1.15 : .95); scene.add(mill); }
// ---------- faces: closed-eye lash lines
const lash = u => { u.eyes.forEach(e => { const r = e.lid.scale.x; e.lash = new THREE.Mesh(new THREE.TorusGeometry(r * .62, r * .1, 8, 24, PI * .8).rotateZ(PI * 1.1), mat('#2a1a1e', .6)); e.lash.scale.y = .62; e.lash.position.set(0, r * .1, r * .95); e.g.add(e.lash); }); return u; };
const lids = (u, k, happy) => u.eyes.forEach(e => { e.lid.rotation.x = lerp(-1.18, .12, k); e.lash.visible = k > 1.6; e.lash.rotation.z = happy ? PI : 0; e.lash.position.y = (happy ? -.2 : .1) * e.lid.scale.x; });
// ---------- clouds
const HANDS = '#ffffff';
const makeCloud = (iris, lidc) => lash(rig(u => {
  const M = mat('#ffffff', .9, { emissive: '#dcebff', emissiveIntensity: .2 }), c = [0, 0, 0], s = [.92, .68, .62]; u.M = M; u.puffs = [];
  u.head.add(ball(M, 0, 0, 0, ...s)); for (const [x, y, z, r] of [[-.85, -.1, -.08, .5], [.85, -.1, -.08, .5], [-.52, .4, -.12, .48], [.08, .58, -.14, .56], [.6, .36, -.12, .46], [-.45, -.34, -.02, .42], [.45, -.34, -.02, .42], [0, -.42, -.02, .44], [-.3, .15, -.45, .58], [.35, .15, -.45, .58], [-1.22, -.22, -.1, .3], [1.22, -.2, -.1, .3], [-.98, .2, -.15, .33], [.98, .2, -.15, .33]]) { const b = ball(M, x, y, z, r); u.puffs.push([b, r]); u.head.add(b); }
  eyesOn(u, .31, .13, .43, .19, irisTex(iris, '#1c2a6b'), lidc, .14); u.nose = ball('#ff8fa8', 0, -.07, .62, .115, .1, .09, .3); u.head.add(u.nose);
  u.mouth = mouth(u.head, c, s, 0, -.2, .2, .2); cheeks(u, c, s, .53, -.12, '#ff9fc0', .11);
  u.o = new THREE.Group(); u.o.add(ball('#7c1f33', 0, -.33, .53, .15, .17, .06, .5), ball('#ff7d8c', 0, -.42, .57, .09, .06, .04)); u.head.add(u.o);
  u.frown = new THREE.Mesh(new THREE.TorusGeometry(.14, .03, 10, 24, PI * .8).rotateZ(PI * .1), mat('#7c1f33', .5)); u.frown.position.set(0, -.38, .57); u.head.add(u.frown);
  u.brow = [-1, 1].map(k => { const b = mesh(new THREE.CapsuleGeometry(.026, .17, 4, 10).rotateZ(PI / 2), mat('#8fa9d6', .7), .31 * k, .39, .56); b.castShadow = false; u.head.add(b); return [b, k]; });
  for (const k of [-1, 1]) arm(u, k, 1.12, -.2, .28, M, .2, .16);
}));
const cloud = makeCloud('#6fb4ff', '#e4efff'), kids = [makeCloud('#ffb03a', '#e4efff'), makeCloud('#8be04e', '#e4efff'), makeCloud('#c78bff', '#e4efff')];
// ---------- butterfly
const bf = lash(rig(u => {
  const c = [0, 0, 0], s = [.42, .4, .38], M = mat('#8a63f0', .45); u.body.add(ball(M, 0, -.52, -.03, .15, .34, .15), ball('#ffd23e', 0, -.5, -.03, .158, .06, .158), ball('#ffd23e', 0, -.68, -.03, .135, .05, .135)); u.head.add(ball(M, ...c, ...s));
  for (const k of [-1, 1]) { const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(.13 * k, .34, 0), V(.2 * k, .62, .03), V(.38 * k, .76, .05)]), 16, .03, 8); u.head.add(mesh(g, M), ball('#ff7fb8', .4 * k, .78, .05, .09)); }
  eyesOn(u, .16, .04, .25, .145, irisTex('#ff9f3f', '#5a1f4a'), '#8a63f0', .15); u.mouth = mouth(u.head, c, s, 0, -.13, .11, .12); cheeks(u, c, s, .3, -.1, '#ff8fc3', .065);
  u.wings = [-1, 1].map(k => { const w = new THREE.Group(); w.position.set(.1 * k, -.4, -.1); const up = ball('#ff6fae', .58 * k, .42, 0, .56, .5, .045, .4), lo = ball('#ff9f3f', .45 * k, -.28, 0, .38, .38, .045, .4); up.rotation.z = .5 * k; w.add(up, lo, ball('#ffd9ea', .62 * k, .46, .03, .3, .27, .04, .4), ball('#fff0b0', .47 * k, -.28, .03, .2, .2, .04, .4), ball('#5fd3ff', .66 * k, .5, .05, .13, .13, .035, .4)); u.body.add(w); return [w, k]; });
}));
// ---------- puppy, piglet, sheep
const puppy = lash(rig(u => {
  const col = '#f2b269', M = mat(col, .6), BR = mat('#9c5a2b', .65), CR = mat('#fff1dc', .65), c = [0, 0, 0], s = [.6, .55, .53], sn = [0, -.17, .32], sr = [.29, .21, .29]; u.head.position.y = .98; u.body.add(ball(M, 0, .43, 0, .45, .43, .41), ball(CR, 0, .4, .1, .33, .35, .34)); u.head.add(ball(M, ...c, ...s), ball(CR, ...sn, ...sr), ball('#2a1a1e', 0, -.05, .6, .085, .06, .05, .15), decal(ell(.25, .09, .22, .24), c, s, .006, BR));
  u.ears = [-1, 1].map(k => { const g = new THREE.Group(); g.position.set(.47 * k, .36, -.02); const b = ball(BR, .1 * k, -.26, 0, .17, .36, .11); b.rotation.z = .2 * k; g.add(b); u.head.add(g); return [g, k]; });
  const tl = new THREE.Group(); tl.position.set(0, .35, -.36); const q = mesh(new THREE.CapsuleGeometry(.085, .36, 6, 14), M, 0, .2, -.08); q.rotation.x = -.4; tl.add(q, ball(CR, 0, .4, -.17, .09)); u.body.add(tl); u.tail = tl;
  const co = mesh(new THREE.TorusGeometry(.33, .06, 12, 36), mat('#3f8cf5', .5), 0, .64, .02); co.rotation.x = PI / 2 - .1; u.body.add(co, ball('#ffd23e', 0, .56, .38, .08, .08, .03, .2));
  eyesOn(u, .235, .1, .38, .17, irisTex('#9a5a2c', '#2f170c'), col); u.mouth = mouth(u.head, sn, sr, 0, -.21, .15, .13); cheeks(u, c, s, .43, -.1, '#ff9a7a', .085); for (const k of [-1, 1]) arm(u, k, .4, .62, .06, M, .22, .125); feet(u, CR, .2, .22);
}));
const piggy = lash(rig(u => {
  const col = '#ffa6c1', M = mat(col, .45), P2 = mat('#ff7fa6', .45), c = [0, 0, 0], s = [.61, .55, .54]; u.head.position.y = .98; u.body.add(ball(M, 0, .44, 0, .5, .45, .45), ball('#ffd3df', 0, .4, .1, .38, .36, .37, .5)); u.head.add(ball(M, ...c, ...s)); u.snout = new THREE.Group(); u.snout.add(ball(P2, 0, -.1, .52, .19, .145, .12)); for (const k of [-1, 1]) u.snout.add(ball('#b83f68', .065 * k, -.1, .635, .032, .05, .02)); u.head.add(u.snout);
  u.ears = [-1, 1].map(k => { const g = new THREE.Group(); g.position.set(.34 * k, .43, .02); const e = mesh(new THREE.ConeGeometry(.17, .34, 22), M, .05 * k, .1, 0); e.rotation.set(.35, 0, -.4 * k); e.scale.z = .55; const f = mesh(new THREE.ConeGeometry(.1, .22, 18), P2, .05 * k, .09, .06); f.rotation.copy(e.rotation); f.scale.z = .5; g.add(e, f); u.head.add(g); return [g, k]; });
  const P = []; for (let i = 0; i <= 30; i++) { const a = i / 30 * 4 * PI; P.push(V(cos(a) * .09, sin(a) * .09, -i * .009)); } const tl = new THREE.Group(); tl.position.set(0, .45, -.42); tl.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 60, .035, 8), P2)); u.body.add(tl); u.tail = tl;
  eyesOn(u, .25, .11, .38, .175, irisTex('#5fc3a0', '#14524a'), col); u.mouth = mouth(u.head, c, s, 0, -.27, .15, .14); cheeks(u, c, s, .44, -.13, '#ff5f8f', .09); for (const k of [-1, 1]) arm(u, k, .44, .63, .06, M, .22, .13); feet(u, P2, .21, .22);
}));
const shorts = canv(256, 128, (g, w, h) => { g.fillStyle = '#4d8df5'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; for (let j = 0; j < 4; j++) for (let i = 0; i < 9; i++) { g.beginPath(); g.ellipse((i + (j % 2) * .5) * 28 + 8, j * 32 + 16, 6, 7, 0, 0, 7); g.fill(); } });
const sheep = lash(rig(u => {
  const F = mat('#ffd9c2', .55), WO = mat('#ffffff', .92, { emissive: '#e8efff', emissiveIntensity: .18 }), DK = mat('#5d4a63', .5), c = [0, 0, 0], s = [.54, .52, .51]; u.head.position.y = .98; u.F = F; u.body.add(ball(F, 0, .44, 0, .39, .42, .36)); const sh = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24, 0, 2 * PI, PI * .52, PI * .48), new THREE.MeshStandardMaterial({ map: shorts, roughness: .7, side: THREE.DoubleSide })); sh.scale.set(.42, .45, .39); sh.position.y = .45; u.shorts = sh; u.body.add(sh); u.head.add(ball(F, ...c, ...s));
  u.wB = new THREE.Group(); u.wB.position.y = .44; u.wB.add(ball(WO, 0, 0, -.02, .5, .45, .44)); for (let i = 0; i < 26; i++) { const y = 1 - 2 * (i + .5) / 26, r = Math.sqrt(1 - y * y), a = i * 2.4; const x = cos(a) * r, z = sin(a) * r; u.wB.add(ball(WO, x * .42, y * .36, z * .36, .185)); } u.body.add(u.wB);
  u.wH = new THREE.Group(); for (const [x, y, z, r] of [[0, .5, .12, .23], [-.26, .45, .12, .2], [.26, .45, .12, .2], [-.14, .62, -.05, .22], [.15, .62, -.05, .22], [-.46, .3, -.05, .21], [.46, .3, -.05, .21], [-.3, .5, -.2, .26], [.3, .5, -.2, .26], [0, .5, -.3, .3], [-.42, .02, -.25, .24], [.42, .02, -.25, .24], [0, .1, -.42, .3], [-.3, -.2, -.3, .22], [.3, -.2, -.3, .22]]) u.wH.add(ball(WO, x, y, z, r)); u.head.add(u.wH); u.tuft = mesh(new THREE.TorusGeometry(.05, .018, 8, 18, PI * 1.5), F, 0, .56, 0); u.head.add(u.tuft);
  u.ears = [-1, 1].map(k => { const g = new THREE.Group(); g.position.set(.5 * k, .12, .02); const e = ball(F, .18 * k, -.05, 0, .22, .1, .07), f = ball('#ffb0b8', .19 * k, -.05, .04, .15, .06, .04); e.rotation.z = f.rotation.z = -.35 * k; g.add(e, f); u.head.add(g); return [g, k]; });
  u.nose = ball('#ff8f9f', 0, -.08, .51, .075, .05, .04, .3); u.head.add(u.nose); eyesOn(u, .215, .08, .36, .165, irisTex('#c78bff', '#4a2a86'), '#ffd9c2'); u.mouth = mouth(u.head, c, s, 0, -.2, .14, .14); cheeks(u, c, s, .37, -.14, '#ff8f9f', .08); for (const k of [-1, 1]) arm(u, k, .42, .62, .1, F, .21, .11); feet(u, DK, .19, .2);
  u.o = new THREE.Group(); u.o.add(ball('#7c1f33', 0, -.28, .43, .1, .12, .05, .5)); u.head.add(u.o);
}));
const FR = [puppy, piggy, sheep];
// ---------- hats: spinner cap, straw hat, little green bowler
const cap = new THREE.Group(), prop = new THREE.Group(), straw = new THREE.Group(), bowl = new THREE.Group(); { const half = (c, a, b) => mesh(new THREE.SphereGeometry(.4, 24, 16, a, b, 0, PI / 2), mat(c, .5, { side: THREE.DoubleSide })); for (let i = 0; i < 6; i++) cap.add(half(['#ff5f6d', '#ffd23e', '#3f9cf5'][i % 3], i * PI / 3, PI / 3 + .01)); cap.add(ball('#ff5f6d', 0, .02, .36, .3, .035, .22), mesh(new THREE.CylinderGeometry(.02, .02, .16, 8), WHITE, 0, .46, 0)); prop.position.y = .55; prop.add(ball('#3fc65a', .2, 0, 0, .2, .02, .07), ball('#ffa63d', -.2, 0, 0, .2, .02, .07), ball('#ffffff', 0, 0, 0, .045)); cap.add(prop);
  straw.add(mesh(new THREE.CylinderGeometry(.68, .7, .05, 44), mat('#ffdf8a', .85)), mesh(new THREE.SphereGeometry(.4, 32, 16, 0, 2 * PI, 0, PI / 2), mat('#ffdf8a', .85)), mesh(new THREE.CylinderGeometry(.4, .41, .11, 36), mat('#a86bff', .6), 0, .07, 0), ball('#ff6fae', .3, .12, .28, .1, .1, .05), ball('#ffd23e', .32, .12, .31, .05));
  bowl.add(mesh(new THREE.TorusGeometry(.4, .06, 12, 40).rotateX(PI / 2), mat('#2fae62', .5)), mesh(new THREE.SphereGeometry(.39, 32, 16, 0, 2 * PI, 0, PI / 2), mat('#3fc873', .5)), mesh(new THREE.CylinderGeometry(.395, .4, .09, 36), mat('#ffd23e', .5), 0, .05, 0)); scene.add(cap, straw, bowl); }
const HATS = [cap, straw, bowl], HY = [[.4, .5, .62], [.36, .46, .58], [.36, .46, .6]], HS = [1, .95, .8]; // HY[hat][head]
// ---------- umbrella, magnifier, feather, puddles, snow, snowman, tears
const umb = new THREE.Group(); { for (let i = 0; i < 8; i++) { const g = new THREE.SphereGeometry(1, 10, 14, i * PI / 4, PI / 4 + .01, 0, PI * .42); umb.add(mesh(g, mat(['#ff6f91', '#fff3dc'][i % 2], .5, { side: THREE.DoubleSide }), 0, -.35, 0)); } umb.children.forEach(m => m.scale.y = .8); umb.add(mesh(new THREE.CylinderGeometry(.03, .03, 1.5, 10), mat('#ffd23e', .4), 0, -.4, 0), mesh(new THREE.TorusGeometry(.1, .03, 8, 20, PI).rotateZ(PI), mat('#a86bff', .4), .1, -1.15, 0), ball('#ffd23e', 0, .48, 0, .06)); scene.add(umb); }
const mag = new THREE.Group(); { mag.add(mesh(new THREE.TorusGeometry(.36, .055, 14, 44), mat('#ffb21f', .25, { metalness: .3 })), mesh(new THREE.CapsuleGeometry(.055, .36, 6, 14), mat('#d9534f', .5), 0, -.62, 0)); const gl = mesh(new THREE.CircleGeometry(.35, 40), mat('#cdefff', .1), 0, 0, -.02); mag.add(gl); mag.eye = eye(0, 0, -.1, .33, irisTex('#5fc3a0', '#14524a'), '#ffa6c1', 0); mag.eye.g.scale.z = .55; mag.eye.lid.rotation.x = -1.3; mag.add(mag.eye.g); scene.add(mag); }
const feather = new THREE.Group(); feather.add(ball('#8fd8ff', 0, .1, 0, .13, .4, .02, .7), ball('#d5f1ff', .03, .12, .012, .07, .3, .02, .7), mesh(new THREE.CylinderGeometry(.012, .016, .95, 8), WHITE, 0, -.05, .02)); scene.add(feather);
const pud = PUD.map(([x, z, a, b]) => { const g = new THREE.CylinderGeometry(1, 1, .02, 48), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const an = Math.atan2(p.getZ(i), p.getX(i)), k = 1 + .09 * sin(an * 3 + x) + .06 * sin(an * 5); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } g.computeVertexNormals(); const m = mesh(g, mat('#5cb8f5', .08), x, gh(x, z) + .02, z); m.castShadow = false; scene.add(m); return m; });
const snowM = (() => { const g = new THREE.PlaneGeometry(44, 20, 160, 80); g.rotateX(-PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, gh(x, z) + .035 * sin(x * 2.1 + z) + .03 * sin(z * 3.1 + x * .7)); } g.computeVertexNormals(); const m = mesh(g, mat('#f3f9ff', .9)); m.castShadow = false; scene.add(m); return m; })();
const o3 = new THREE.Object3D(), tc = new THREE.Color(), gv = V(0, 0, 0), qt = new THREE.Quaternion();
const inst = (g, m, n, f, sh = false) => { const q = new THREE.InstancedMesh(g, m, n); q.frustumCulled = false; q.castShadow = sh; q.D = [...Array(n)].map((_, i) => f(i)); scene.add(q); return q; };
const drops = inst(new THREE.SphereGeometry(1, 8, 8), mat('#5fb8ff', .15, { emissive: '#3f8fe0', emissiveIntensity: .25 }), 260, () => [rr(-1, 1), rr(-1.6, 2.6), rr(0, 1), rr(.8, 1.2)]);
const rings = inst(new THREE.TorusGeometry(1, .1, 6, 24).rotateX(PI / 2), mat('#d9f1ff', .3), 40, () => [rr(-1, 1), rr(-.4, 2.4), rr(0, 1), rr(0, 1)]);
const flakes = inst(new THREE.SphereGeometry(1, 10, 8), mat('#ffffff', .8, { emissive: '#ffffff', emissiveIntensity: .25 }), 260, () => [rr(-1, 1), rr(-3, 3), rr(0, 1), rr(.03, .065), rr(0, 6)]);
const leaves = inst(new THREE.SphereGeometry(1, 10, 8), mat('#ffffff', .6), 46, () => [rr(0, 1), rr(0, 1), rr(-1.5, 2), rr(.8, 1.4), rr(0, 6)], true); for (let i = 0; i < 46; i++) leaves.setColorAt(i, tc.set(['#7fd65a', '#ffa63d', '#ff7f6d', '#ffd23e'][i % 4]));
const tears = inst(new THREE.SphereGeometry(1, 12, 10), mat('#6fc3ff', .1, { emissive: '#4fa3f0', emissiveIntensity: .3 }), 16, i => [i % 2 ? 1 : -1, i / 16]);
const gusts = [...Array(9)].map((_, i) => { const P = [], L = 1.6; for (let j = 0; j <= 16; j++) P.push(V(-L + j / 16 * L * 1.6, .06 * sin(j * .7), 0)); for (let j = 1; j <= 14; j++) { const a = j / 14 * PI * 1.7, r = .24 * (1 - j / 22); P.push(V(L * .6 + sin(a) * r, .24 - cos(a) * r - (.0), 0)); } const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 70, .03, 8), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .75, toneMapped: false })); m.D = [rr(0, 1), i / 9, rr(-1.5, 1.8), rr(.7, 1.2), i % 2 ? 1 : -1]; scene.add(m); return m; });
const SNW = mat('#ffffff', .9, { emissive: '#dcebff', emissiveIntensity: .2 }), sm = new THREE.Group(), smB = ball(SNW, 0, .62, 0, .7, .66, .66), smH = new THREE.Group(), carrot = mesh(new THREE.ConeGeometry(.09, .5, 16).rotateX(PI / 2), mat('#ff8a2a', .5), 0, -.03, .62); { smH.add(ball(SNW, 0, 0, 0, .46, .43, .44)); smH.coal = new THREE.Group(); smH.eyes = new THREE.Group(); for (const k of [-1, 1]) { smH.coal.add(ball(DARK, .16 * k, .1, .4, .055)); const e = eye(.17 * k, .09, .3, .15, irisTex('#5fc3a0', '#14524a'), '#ffffff', .1 * k); e.lid.rotation.x = -1.2; smH.eyes.add(e.g); } for (let i = -2; i <= 2; i++) smH.coal.add(ball(DARK, i * .07, -.17 + abs(i) * .022, .4 - abs(i) * .012, .025)); smH.add(smH.coal, smH.eyes); smH.position.y = 1.5; sm.add(smB, smH, carrot); for (const y of [.5, .75, .98]) smB.parent.add(ball('#3f8cf5', 0, y, .64 - abs(y - .68) * .22, .055)); scene.add(sm); }
// ---------- rainbow slide
const RB = W ? [3.5, 2.75, -1.1] : [1.5, 2.15, -1.1], RD = W ? .17 : .115, rbC = ['#ff4f5e', '#ff9a2e', '#ffdd2e', '#42cf5a', '#3f9cff', '#a466ff'];
const rbow = rbC.flatMap((c, i) => [-1, 1].map(k => { const cu = new (class extends THREE.Curve { getPoint(q) { const a = PI / 2 * (1 - q); return V(k * (RB[0] - i * RD) * cos(a), (RB[1] - i * RD) * sin(a) - .1, RB[2]); } })(); const m = mesh(new THREE.TubeGeometry(cu, 90, RD * .56, 12), mat(c, .35, { emissive: c, emissiveIntensity: .28 })); m.scale.z = 1; m.frustumCulled = false; scene.add(m); return m; }));
const slideAt = (k) => { const a = PI / 2 * (1 - k), nx = cos(a) / RB[0], ny = sin(a) / RB[1], l = Math.hypot(nx, ny); return [RB[0] * cos(a) + nx / l * RD * .5, RB[1] * sin(a) - .1 + ny / l * RD * .5, RB[2] + .12, -Math.atan2(nx, ny)]; };
const conf = confetti(150), dust = confetti(70), dust2 = confetti(60); for (let i = 0; i < 70; i++) dust.mesh.setColorAt(i, tc.set(i % 3 ? '#ffffff' : '#bfe6ff')); for (let i = 0; i < 60; i++) dust2.mesh.setColorAt(i, tc.set('#ffffff'));
const wool = inst(new THREE.SphereGeometry(1, 14, 10), mat('#ffffff', .92, { emissive: '#e8efff', emissiveIntensity: .2 }), 60, i => [rr(-1, 1), rr(-.3, 1), rr(-1, 1), rr(.09, .2), i % 3], true);
const zz = [0, 1, 2].map(() => { const t = canv(128, 128, g => { g.font = '900 110px Montserrat'; g.textAlign = 'center'; g.lineWidth = 16; g.strokeStyle = '#43207a'; g.strokeText('z', 64, 95); g.fillStyle = '#ffe98a'; g.fillText('z', 64, 95); }); const q = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, toneMapped: false })); scene.add(q); return q; });
const cams = []; const cam = (a, b, w0, w1, u0, u1) => cams.push([a, b, w0, w1 || w0, u0 || w0, u1 || u0 || w1 || w0]);
const keys = (t, L) => { let i = 0; while (i < L.length - 1 && t >= L[i + 1][0]) i++; if (i >= L.length - 1) return L[L.length - 1][1]; const q = ss(L[i][0], L[i + 1][0], t), a = L[i][1], b = L[i + 1][1]; return Array.isArray(a) ? mix3(a, b, q) : lerp(a, b, q); };
const SNZ = [20, 36, 60, 100], CS = W ? 1.05 : .88;
const CH0 = W ? [0, 2.95, -.4] : [0, 2.4, -.4], CW0 = W ? [-2.75, 2.75, 0] : [-.4, 2.5, -.2], CLO = W ? [0, 2.3, .1] : [0, 2.05, .1], CUN = W ? [0, 1.15, -.3] : [0, .95, -.3];
// t = seconds -> position keys for the cloud
const CK = [[0, W ? [-7, 3.1, -1] : [-3.6, 3.0, -1]], [3.4, CH0], [34, CH0], [35.8, CW0], [44, CW0], [45.5, CH0], [68, CH0], [70, CLO], [76, CLO], [77, CH0], [104, CH0], [104.8, CUN], [108, CUN], [108.01, CH0], [200, CH0]];
const TK = [['#ffffff', 0], ['#ffffff', 18], ['#9fb6e0', 19.9], ['#9fb6e0', 26.5], ['#ffffff', 29], ['#ffffff', 34], ['#cfeef0', 35.8], ['#cfeef0', 43.5], ['#ffffff', 45], ['#ffffff', 58], ['#cfe0ff', 59.9], ['#ffffff', 62], ['#ffffff', 67], ['#b9cbe8', 69], ['#b9cbe8', 72], ['#ffffff', 75], ['#ffffff', 98], ['#ffd3ea', 99.9], ['#ffffff', 102], ['#ffffff', 200]].map(([c, a]) => [a, new THREE.Color(c).toArray()]);
const hatPos = (h, i, o) => { const u = FR[i]; gv.set(0, HY[h][i], -.03); u.head.localToWorld(gv); u.head.getWorldQuaternion(qt); o.p = gv.toArray(); o.q = qt.clone(); o.s = u.root.scale.x * HS[h]; return o; };

function world(t) {
  const m = sung(t), sw = sin(t * .8) * .12; conf.at(-1); dust.at(-1); dust2.at(-1);
  const rainK = ss(20.1, 20.7, t) * (1 - ss(26.6, 27.6, t)), windK = ss(36, 36.4, t) * (1 - ss(43, 44, t)), snowK = ss(60, 60.6, t) * (1 - ss(70, 72.5, t)), cover = ss(60.4, 62.6, t) * (1 - ss(71.5, 75, t)), sadK = ss(67.8, 69, t) * (1 - ss(71.8, 73, t));
  tint.material.opacity = Math.max(.55 * rainK, .28 * windK, .5 * snowK); tint.material.color.set(snowK > 0 ? '#d5e6f7' : windK > 0 ? '#9fcfd8' : '#6f86b0'); sun.intensity = 2.7 - 1.1 * rainK - .5 * snowK - .3 * windK; sun.color.set(rainK > .3 ? '#dfe9ff' : '#fff0d2'); hemi.intensity = 1 + .15 * rainK;
  blades.rotation.z = -(t * .9 + 9 * (t < 36 ? 0 : t > 44 ? 6 : (t - 36) * .75));
  snowM.visible = cover > .01; snowM.position.y = lerp(-.4, .1, cover); const lift = .08 * cover;
  // ----- sneezes
  let since = 99, inh = 0; for (const a of SNZ) { if (t >= a && t < a + 3) since = t - a; if (t >= a - 2 && t < a) { const x = (a - t); inh = x > 1.5 ? .35 * ss(2, 1.75, x) : x > 1 ? .35 + .3 * ss(1.5, 1.25, x) : .65 + .35 * ss(1, .7, x); } }
  const sz = since < 1.1 ? (1 - ss(.7, 1.1, since)) : 0, kick = since < 3 ? Math.exp(-since * 5) * cos(since * 14) : 0;
  // ----- cloud
  { const u = cloud, r = u.root, big = 1 + .16 * inh - .13 * kick; let p = keys(t, CK); const wd = inn(t, 35, 44.5) ? 1 : 0; let ry = 0, rx = 0, rz = 0, mo = m, eyeK = 0, happy = false, arms = null, cross = 0, up = 0, side = 0, o = 0, en = .55, fr = 0, nw = 0;
    if (t < 3.4) { ry = .35 * (1 - ss(2, 3.4, t)); arms = 1.4 + .5 * sin(t * PI * 2); }
    if (inn(t, 4, 6)) { rz = .12 * sin(t * PI * 2); eyeK = 0; } if (inn(t, 6, 8)) up = .15;
    if (inn(t, 8, 10)) { nw = 1; cross = 1; mo = m * .6; } if (inn(t, 10, 12)) { nw = 1; mo = .1; o = .35 + .2 * sin(t * PI * 2); arms = 1.6; }
    for (const a of [16, 32, 56, 96]) if (inn(t, a, a + 2)) { nw = 1; if (a !== 96) cross = 1; mo = m; }
    if (inh > 0) { rx = -.28 * inh; o = .4 + .7 * inh * (.6 + .4 * sung(t)); eyeK = 1.1 * ss(.3, 1, inh); arms = 1 + 1.5 * inh; nw = .6; en = .1; }
    if (sz > 0) { rx = .38 * sz; o = 1.25 * sz; eyeK = 2; arms = 2.2; en = .15; }
    if (inn(t, 21.2, 28)) { mo = m; rx = .1; up = .25; arms = 1.5 + .4 * sin(t * PI * 2); } if (inn(t, 34.5, 45)) ry = (W ? .55 : .35) * wd * ss(34.5, 35.5, t) * (1 - ss(43.8, 44.5, t)); if (inn(t, 37, 43.5)) { o = .75 + .15 * sin(t * 9); mo = 0; up = .1; rz = .05 * sin(t * 6); }
    if (inn(t, 44, 50)) { up = .35; side = W ? .35 : .25; rx = .1; } if (inn(t, 50, 52)) { up = .3; side = .3; o = .6 * (t < 50.8 ? 1 : 0); mo = .7; }
    if (inn(t, 61.1, 66)) { up = .3; rx = .08; } if (inn(t, 66.5, 68)) { up = .3; o = .7; }
    if (inn(t, 68, 72)) { fr = 1; mo = 0; en = .15; arms = .5; rz = .06 * sin(t * 3); up = .2; eyeK = .3 + .25 * hop(t, 1); if (inn(t, 70, 72)) { fr = m > .3 ? 0 : 1; mo = m * .7; if (!fr) mo = Math.max(mo, .3); } } if (inn(t, 72, 76)) { eyeK = inn(t, 73.2, 74.6) ? 2 : 0; happy = true; en = .4; arms = 1.6; up = .2; }
    if (inn(t, 76, 78)) { up = .4; rx = .1; side = .12 * sin(t * 6); } if (inn(t, 78, 80)) { const f = (t - 78) / 2; side = .5 * sin(f * 9); up = .1; } if (inn(t, 80, 82)) up = t < 81 ? -.2 : .4; if (inn(t, 82, 84)) { up = -.5; side = .15; mo = m; rz = .05 * sin(t * 20) * ss(83, 84, t); arms = 1.9; }
    if (inn(t, 84, 86)) { up = -.45; o = .8; arms = 2.4; } if (inn(t, 86, 88)) { side = .45; up = -.05; mo = .7; en = .3; } if (inn(t, 88, 90)) { up = -.4; eyeK = inn(t, 89, 89.8) ? 2 : 0; happy = true; } if (inn(t, 90, 92)) { cross = .8; nw = 1; o = t > 91 ? .5 : 0; mo = .5; en = .2; }
    if (inn(t, 101.2, 104)) { mo = .8; arms = 2.2; } if (inn(t, 104.2, 108)) { up = -.4; mo = Math.max(m, .5); arms = 2.3; side = inn(t, 106, 108) ? .4 : 0; en = .8; }
    if (inn(t, 108, 110)) arms = .7 + .5 * sin(t * PI * 4); if (inn(t, 110, 112)) { rz = .22 * sin(t * PI); arms = 2.4; } if (inn(t, 113, 114)) { en = 0; } if (inn(t, 114, 116)) { ry = .25 * sin(t * PI * 2); arms = 1.9; }
    if (inn(t, 116, 120)) { up = .35; side = W ? .15 : .1; } if (inn(t, 120, 121.2)) { o = .9; up = .3; arms = 2.5; } if (t >= 122) { mo = .8; if (t > 123.2) { eyeK = 2; happy = true; } arms = 1.8 + .4 * sin(t * PI * 4); }
    r.position.set(p[0] + .06 * sin(t * 1.1), p[1] + .07 * sin(t * PI / 2), p[2] + .35 * sz); r.scale.set(CS * big * (1 + .1 * kick), CS * big * (1 - .1 * kick), CS * big); if (inn(t, 104.2, 108)) r.scale.multiplyScalar(lerp(1, W ? .85 : .7, ss(104.2, 104.8, t))); r.rotation.set(rx, ry, rz); pose(u, t, .1, mo, en); u.body.position.y *= .4;
    u.o.visible = o > .05; if (u.o.visible) { u.o.scale.set(1, Math.max(.3, o), 1); u.o.position.y = -.33 * (1 - Math.max(.3, o)); u.mouth.forEach(q => q.visible = false); } u.frown.visible = fr > 0 && o < .05; if (u.frown.visible) u.mouth.forEach(q => q.visible = false);
    if (arms !== null) u.arms.forEach(q => q.p.rotation.z = q.side * arms); u.eyes.forEach((e, i) => { e.lash.visible = false; e.ro.rotation.x = up + cross * .3; e.ro.rotation.y = side + (cross ? (i ? -1 : 1) * .5 * cross : e.ro.rotation.y * .5); }); if (eyeK) lids(u, eyeK, happy);
    u.nose.scale.set(.115 * (1 + .12 * nw * sin(t * 25)), .1 * (1 - .1 * nw * sin(t * 25)), .09); u.nose.position.x = .035 * nw * sin(t * 19); const sad = Math.max(sadK, .5 * inh); u.brow.forEach(([b, k]) => { b.rotation.z = -k * (.1 + .4 * sad - .5 * sz); b.position.y = .4 + .04 * inh + (o > .5 && !sz ? .04 : 0) - .05 * sz; });
    u.puffs.forEach(([b, r0], i) => b.scale.setScalar(r0 * (1 + .035 * sin(t * PI + i * 1.3) + .06 * inh * sin(t * 30 + i) + (i === 3 && inn(t, 82, 84) ? .06 * sin(t * 26) : 0)))); const c = keys(t, TK); u.M.color.setRGB(...c); u.M.emissive.set(inn(t, 98, 102) ? '#ffc3ea' : rainK > .2 ? '#7f9fd8' : '#dcebff'); r.updateMatrixWorld(true); }
  const cp = cloud.root.position;
  if (since < 1.7) { gv.set(0, -.15, .8); cloud.head.localToWorld(gv); (t > 99 ? conf : dust).at(since * 1.2, gv.x, gv.y - .3, gv.z); }
  // ----- friends
  const FZ = inn(t, 113, 114) ? 113 + Math.floor((t - 113) * 4 > 2 ? 2 : (t - 113) * 4) * .25 : 0;
  FR.forEach((u, i) => { const sg = i - 1, r = u.root; let [x, y, z] = HM[i], s = SC, ry = 0, rx = 0, rz = 0, mo = m, en = 1, arms = null, ax = 0, up = -.3, side = 0, eyeK = 0, happy = false, hx = 0, hy = 0, O = 0, T = t;
    ry = -sg * .15; y += lift; const ctr = (k, zz2 = .35) => { x = lerp(x, W ? 0 : 0, k); z = lerp(z, HM[1][2] + zz2, k); }, sideTo = (n, k) => { x = lerp(x, HM[n][0], k); z = lerp(z, HM[n][2], k); };
    if (t < 4) { up = -.4; hx = -.18; side = -.35 * (1 - ss(1, 3.4, t)); arms = i === 1 ? null : (t > 1 ? 2.3 + .4 * sin(t * PI * 4) : .6); mo = .5; en = .6; } if (inn(t, 4, 10)) { hx = -.12; }
    if (inn(t, 10, 12)) { arms = 2.75; en = .4; mo = Math.max(m * .7, .3); hx = -.1; rz = .05 * sin(t * 24) * ss(11, 12, t); }
    for (const a of [12, 28, 52, 92]) if (inn(t, a, a + 6)) { hx = -.14; const b = (t - a) / 2; if (b < 1) arms = 1.7 + .7 * sin(t * PI * 2 + i); else if (b < 2) { hy = .3 * sin(t * PI); } else { arms = 2.2; hx = -.05; } }
    if (inn(t, 96, 98)) { arms = 1.8; hx = -.1; mo = m; u.head.rotation.y = 0; }
    if (inh > 0) { hx = -.3 * inh; mo = m; en = .15; arms = .8 + 1.4 * inh; up = -.4; if (t > 90) eyeK = 1.1 * ss(.4, 1, inh); y += .05 * inh; }
    if (since < .9) { const e = 1 - ss(.5, .9, since); rx = -.22 * e; arms = 2.6; mo = .9; z += .25 * e; en = .2; if (t > 99) { rx = .3 * e; eyeK = 2; } }
    // rain
    if (inn(t, 21.2, 24)) { y += .28 * hop(t + i * .25, 1); en = .5; arms = i === 1 ? 2.5 : 2.1 + .5 * sin(t * PI * 2); mo = Math.max(m, .5); } if (inn(t, 24, 26)) { y += .35 * hop(t, 2) * (i !== 1); if (i !== 1) { arms = 2.5; ry = (t - 24) * PI * (i ? -1 : 1) - sg * .15; } else arms = 2.5; en = .5; }
    if (inn(t, 26, 28)) { if (i === 0) { const k = ss(26, 26.3, t) * (1 - ss(27.5, 27.8, t)); hy = .55 * sin(t * 34) * k; rz = .16 * sin(t * 34 + 1) * k; eyeK = k > .4 ? 2 : 0; arms = 1.3; ax = .5 * sin(t * 30) * k; if (!W) { x = lerp(x, 0, 0); } } else { ry = -.5; side = -.4; up = 0; eyeK = t > 26.4 && t < 27.6 ? 2 : 0; arms = i === 1 ? 2.5 : 1.8; mo = .2; } }
    // wind
    if (inn(t, 36, 44)) { const w = W ? [[-1.0, .8], [.75, 1.15], [2.45, .7]][i] : null, k = ss(35.2, 36, t) * (1 - ss(43.6, 44, t)); if (w) { x = lerp(x, w[0], k); z = lerp(z, w[1], k); y = gh(x, z); } if (t < 42) { rz = -(.2 + .07 * sin(t * 13 + i)) * windK; arms = t < 38.4 ? 2.7 : 2.0 + .5 * sin(t * 12 + i); en = .25; mo = Math.max(m, .4); up = t > 38.4 ? -.5 : -.2; eyeK = t < 38.4 && t > 36.6 ? .6 : 0; if (inn(t, 40, 42)) { hx = -.25; hy = .35 * sin(t * 5 + 1); arms = 2.6; } } else { arms = i === 1 ? 1.9 + .5 * sin(t * PI * 4) : 1.6; en = .5; hy = inn(t, 43, 44) ? .35 * sin(t * PI * 4) : 0; up = i === 1 ? 0 : -.5; mo = Math.max(m, .3); } }
    if (inn(t, 34, 36) && W) { const w = [[-1.0, .8], [.75, 1.15], [2.45, .7]][i], k = ss(34.4, 35.6, t); x = lerp(x, w[0], k); z = lerp(z, w[1], k); y = gh(x, z); }
    // is the sheep a cloud?
    if (inn(t, 44, 52)) { en = .6; if (i === 2) { sideTo(1, ss(44, 44.6, t)); z += .3 * ss(44, 44.6, t); y = gh(x, z); s *= 1.08; up = -.35; mo = t < 50 ? .1 : m; ry = 0; if (t < 46) { hy = 0; } if (inn(t, 46, 48)) ry = (t - 46) * PI; if (inn(t, 48, 50)) { hy = .35 * sin(t * PI); up = -.4 * hop(t, .5); } if (t >= 50) { en = .5; up = 0; arms = t < 50.9 ? 2.4 : 1.2 + .3 * sin(t * PI * 2); mo = Math.max(m, t < 50.7 ? .95 : 0); y += .4 * Math.max(0, sin(clamp((t - 50) / .5) * PI)); rx = t > 51 ? .2 * sin(clamp((t - 51) / .8) * PI) : 0; } }
      else { if (i === 1) { sideTo(2, ss(44, 44.5, t)); } y = gh(x, z); const K = i ? -1 : 1; ry = .55 * K; side = .3 * K; up = 0; arms = inn(t, 46, 50) ? 1.7 + .2 * sin(t * PI * 2) : 1.1; mo = t < 50 ? m : (t < 51.4 ? .9 : .4); if (t >= 50 && t < 50.8) { rz = .2 * K * sin((t - 50) / .8 * PI); y += .2 * sin((t - 50) / .8 * PI); arms = 2.6; } } }
    // snow
    if (inn(t, 61, 64)) { hx = -.25; mo = .9; arms = 1.9 + .3 * sin(t * PI * 2); en = .5; if (i === 1 && t > 62) { const k = (t - 62) / 1.7; arms = 1.6; rz = -k * 2 * PI * (k < 1 ? 1 : 0); x += (W ? .55 : .3) * sin(clamp(k) * PI * 2); y += .45 * sin(clamp(k) * PI * 2) ** 2; en = 0; if (k < 1) { const h = .72 * s; y += h * (1 - cos(rz)); x += h * sin(rz); } } }
    if (inn(t, 64, 68)) { if (i === 1) { en = 0; rz = 0; if (t < 66.8) r.visible = false; else { mo = .95; arms = 2.6; y += .45 * sin(clamp((t - 66.8) / .5) * PI); en = .5; up = 0; } } else { ry = -sg * .75; up = -.05; side = -sg * .2; arms = t < 66 ? 1.5 + .35 * sin(t * PI * 4) : 2.3; x += -sg * (W ? .75 : .12) * ss(64, 64.4, t); if (t >= 66.8) { y += .25 * sin(clamp((t - 66.8) / .5) * PI); mo = .95; x += sg * .12; } en = .6; mo = Math.max(mo, .3); } }
    if (i !== 1 || !inn(t, 64, 66.8)) r.visible = true; if (i === 1 && inn(t, 63.75, 66.8)) r.visible = false;
    // sad cloud, hug
    if (inn(t, 68, 72)) { en = .15; arms = 1.0; ax = -.9; x += .018 * sin(t * 45 + i); up = -.4; hx = -.15; mo = .1; } if (inn(t, 72, 76)) { const k = ss(72, 73, t); x += -sg * (W ? .85 : .08) * k; z -= (i === 1 ? .15 : .1) * k; y = gh(x, z) + lift; arms = i === 1 ? 2.6 : 2.2; hx = -.2; up = -.45; rz = -sg * .12 * k; eyeK = inn(t, 73.2, 74.6) ? 2 : 0; happy = true; en = .5; }
    // who is it?
    if (inn(t, 76, 84)) { const f = t < 78 ? 0 : t < 80 ? 2 : t < 82 ? 1 : -1; en = .6; if (f === i) { const a = f === 0 ? 76 : 78; if (f !== 1) { const k = ss(a, a + .35, t); sideTo(1, k); z += .25 * k; y = gh(x, z) + .5 * sin(clamp((t - a) / .35) * PI); } ry = 0; s *= 1.05; const no = t > a + 1; if (f !== 1) { if (no) { hy = .5 * sin((t - a - 1) * PI * 4); arms = 1.4 + .25 * sin(t * PI * 4); mo = Math.max(m, .3); up = 0; } else { arms = f === 0 ? 1.5 : 1.9; up = -.45; hx = -.1; } } else { arms = 1; up = t < 81 ? -.4 : .35; hx = t < 81 ? -.28 : .3; ax = -1.2; } }
      else if (f >= 0 && f !== 1 && i === 1) { sideTo(f, ss(76, 76.3, t)); y = gh(x, z); arms = 1.4; ry = f ? -.6 : .6; side = f ? -.3 : .3; } if (f === 1 && i !== 1) { up = t < 81 ? -.5 : .35; hx = t < 81 ? -.25 : .25; arms = 1.2; } if (f === -1) { arms = 1.75; hx = -.12; hy = .35 * sin(t * PI + i); } }
    if (inn(t, 84, 92)) { mo = Math.max(m, t < 86 ? .9 : .3); arms = t < 86 ? 2.6 : 1.7 + .4 * sin(t * PI * 2); hx = -.18; up = -.45; if (t < 85) y += .4 * hop(t, 2); if (inn(t, 88, 90)) arms = .9; if (inn(t, 90, 92)) { arms = 2.0; mo = .4; } }
    // rainbow
    if (inn(t, 101, 104)) { arms = 2.5; hx = -.2; mo = Math.max(m, .7); y += .2 * hop(t + i * .17, 1); }
    if (inn(t, 104, 108)) { const a = 104.1 + i * .4, sa = 106.05 + i * .45, st = W ? .74 : .56, k0 = W ? .13 - i * .13 : .12 - i * .13, q = clamp((t - a) / .7), side0 = d => { const p = slideAt(abs(d)); return [d < 0 ? -p[0] : p[0], p[1], p[2], d < 0 ? -p[3] : p[3]]; };
      const go = clamp((t - sa) / .85), k = lerp(k0, .97, go * go), P = side0(k), e = ss(0, 1, q); if (q > 0) { x = lerp(x, P[0], e); y = lerp(y, P[1], e) + .7 * sin(q * PI); z = lerp(z, P[2], e); rz = P[3] * e; s = lerp(s, st * .82, e); if (q < 1) ry += e * 2 * PI; en = q < 1 ? .2 : .35; } arms = 2.6; mo = .9; up = 0; if (go >= 1) { const g = clamp((t - sa - .85) / .35), E = W ? on(RB[0] - .4 - i * 1.1, .4) : on(1.0 - i * .85, .5); x = lerp(P[0], E[0], g); y = lerp(P[1], E[1], g) + .35 * sin(g * PI); z = lerp(P[2], E[2], g); rz *= 1 - g; s = lerp(st * .82, SC, g); } }
    // dance
    if (inn(t, 108, 110)) { ry = 0; arms = .55; ax = -.55 - .5 * hop(t, 2); y -= .02; en = .8; up = 0; hx = .08; } if (inn(t, 110, 112)) { ry = 0; rz = .3 * sin(t * PI); arms = 2.7 + .2 * sin(t * PI * 2); en = .4; up = 0; } if (inn(t, 112, 113)) { arms = 1.1; en = .5; up = 0; ry = 0; }
    if (FZ) { const j = Math.round((FZ - 113) * 4), P = [[2.7, .5, 1], [.7, 2.7, -1], [2.3, 2.3, 1]][(j + i) % 3]; T = FZ + .1; en = 0; ry = [.4, -.4, 0][(j + i) % 3]; rz = .22 * P[2]; arms = P; mo = [.5, .9, .1][(j + i) % 3]; up = 0; } if (inn(t, 114, 116)) { ry = 0; hy = t < 115 ? .4 * sin(t * PI * 4) : 0; arms = t < 115 ? 1.4 : 2.6; up = 0; if (t >= 115.4) { y += .4 * sin(clamp((t - 115.4) / .5) * PI); mo = .95; } }
    // sheep's turn
    if (t >= 116) { const k = ss(116, 116.5, t); if (i === 2) { sideTo(1, k); z += .35 * k; y = gh(x, z); s *= 1.1; ry = 0; up = .05; en = t < 118 ? .5 : .12; if (t < 118) { arms = 1.1; } if (inn(t, 118, 120)) { const I = t < 118.5 ? .35 * ss(118, 118.25, t) : t < 119 ? .35 + .3 * ss(118.5, 118.75, t) : .65 + .35 * ss(119, 119.4, t); hx = -.32 * I; O = .5 + .5 * m; eyeK = I; arms = .8 + 1.4 * I; up = -.2; } if (t >= 120) { const q = t - 120, e = 1 - ss(.5, .9, q); rx = .3 * e; O = e > .1 ? 1.1 : 0; eyeK = e > .1 ? 2 : 0; if (q > .9) { up = q < 2 ? .5 : 0; hx = q < 2 ? .22 : 0; arms = t < 122.8 ? .35 : 1.7 + .4 * sin(t * PI * 4); ax = t < 122.8 ? -.7 : 0; x += .02 * sin(t * 40) * (t < 123); mo = q < 1.4 ? .1 : t < 122.6 ? .5 : .95; en = t < 122.6 ? .1 : .7; if (t > 123.6) { eyeK = 2; happy = true; } } } }
      else { if (i === 1) sideTo(2, k); y = gh(x, z); const K = i ? -1 : 1; ry = .5 * K; side = .3 * K; up = 0; arms = t < 118 ? 1.2 : t < 120 ? 2.4 : 1.8; if (inn(t, 118, 120)) { x -= K * .12 * ss(118, 119.5, t); mo = .4; en = .2; } if (inn(t, 120, 121)) { rz = .25 * K * sin((t - 120) * PI); mo = .95; } if (t >= 121.5) { arms = 1.2 + .3 * sin(t * PI * 8); eyeK = 2; happy = true; mo = .9; en = 1; rx = .12 * sin(t * PI * 4); } } }
    r.position.set(x, y, z); r.scale.setScalar(s); r.rotation.set(rx, ry, rz); pose(u, T, i * .5, mo, en); if (FZ) { u.body.position.y = 0; } u.head.rotation.x += hx; u.head.rotation.y = hy;
    if (arms !== null) u.arms.forEach((q, j) => q.p.rotation.z = q.side * (Array.isArray(arms) ? arms[j] : arms)); u.arms.forEach(q => q.p.rotation.x = ax); u.eyes.forEach(e => { e.lash.visible = false; e.ro.rotation.x = up * .75; e.ro.rotation.y = e.ro.rotation.y * .4 + side; }); if (eyeK) lids(u, eyeK, happy);
    u.ears.forEach(([g, k]) => { g.rotation.z = k * (.12 * sin(t * PI * 2 + i) + (i === 0 ? .9 * windK + (inn(t, 26, 27.6) ? .6 + .5 * sin(t * 34) : 0) : 0)); });
    if (i === 2) { const sw2 = inn(t, 118, 120) ? .22 * ss(118, 119.5, t) + .03 * sin(t * 50) : .02 * sin(t * PI * 2), bald = t >= 120.03; u.wB.visible = u.wH.visible = !bald; u.wB.scale.setScalar(1 + sw2); u.wH.scale.setScalar(1 + sw2 * .8); u.shorts.visible = bald; u.tuft.visible = bald; u.o.visible = O > .05; if (O > .05) { u.o.scale.y = O; u.o.position.y = -.28 * (1 - O); u.mouth.forEach(q => q.visible = false); } u.nose.scale.set(.075 * (inn(t, 116, 120) ? 1.25 + .15 * sin(t * 26) : 1), .05, .04); u.nose.position.x = inn(t, 116, 120) ? .02 * sin(t * 20) : 0; }
    if (i === 1) u.snout.scale.set(1 + (inn(t, 96, 98) ? .1 * sin(t * 26) : 0), 1, 1); r.updateMatrixWorld(true); });
  // ----- butterfly
  { const u = bf, r = u.root; let p, s = .4, ry = 0, rz = 0, fl = 14, mo = m, eyeK = 0, peek = 0; const L = (x, y, z) => { gv.set(x, y, z); return cloud.head.localToWorld(gv).toArray(); };
    const TOP = k => L(.1, .92 + .36 * k, -.02), NOSE = () => L(0, .0, .8), circ = (rx, ry2, sp, y, z) => [cp.x + rx * sin(t * sp), y + ry2 * sin(t * sp * 2), z + .5 * cos(t * sp)];
    for (const [a, b] of [[5.2, 6.6], [12.8, 14], [23, 24.6], [28.6, 30], [46.4, 48], [53, 54.6], [64.4, 65.6], [72.6, 73.6], [82.3, 84]]) if (inn(t, a, b)) peek = ss(a, a + .25, t) * (1 - ss(b - .25, b, t)); r.visible = true;
    const FACE = [cp.x + (W ? 1.25 : .82), cp.y + (W ? .45 : .5) + .1 * sin(t * 5), .95];
    if (t < 84) { p = TOP(peek * .55); fl = 0; r.visible = peek > .02; mo = .1; if (peek && t % 1 < .15) eyeK = 1; }
    else if (t < 86) { const q = t - 84; p = mix3(TOP(.3), [cp.x, cp.y + 1.35 + .08 * sin(t * 6), .5], back(q / .45)); s = lerp(.4, .72, ss(0, .4, q)); mo = .9; if (q < .8) ry = q / .8 * 2 * PI; }
    else if (t < 88) { p = mix3([cp.x, cp.y + 1.35, .5], FACE, ss(86, 86.5, t)); s = lerp(.72, W ? .6 : .42, ss(86, 86.5, t)); rz = .1 * sin(t * 4); }
    else if (t < 90) { p = mix3(FACE, TOP(.75), ss(88, 88.5, t)); s = .5; if (t > 88.5) { fl = 2; eyeK = 2; mo = .1; } }
    else if (t < 92.2) { p = mix3(TOP(.75), NOSE(), ss(90, 90.6, t)); s = lerp(.5, .27, ss(90, 90.6, t)); fl = t < 90.6 ? 14 : 4; mo = m; }
    else if (t < 97.6) { p = mix3(NOSE(), circ(W ? 1.9 : 1.05, W ? .3 : .12, 1.4, cp.y + (W ? .2 : -.88), .7), ss(92.2, 93, t)); s = W ? .5 : .36; rz = -.25 * cos(t * 1.4); }
    else if (t < 100) { p = mix3(circ(W ? 1.9 : 1.05, W ? .3 : .12, 1.4, cp.y + (W ? .2 : -.88), .7), NOSE(), ss(97.6, 98.3, t)); s = lerp(.5, .27, ss(97.6, 98.3, t)); fl = 5; mo = .4; }
    else if (t < 116) { const Y = inn(t, 104.4, 108) && W ? 2.3 : W ? 2.9 : 1.5, C = circ(W ? 2.4 : 1.1, W ? .28 : .1, 1.1, Y, .6); if (!W) { const q = ss(104, 104.5, t) * (1 - ss(107.9, 108, t)); C[0] = lerp(C[0], -1.2, q); C[1] = lerp(C[1], 2.35 + .1 * sin(t * 4), q); } p = t < 101.4 ? mix3([cp.x, cp.y, .8], [cp.x + (W ? 2 : .9), cp.y + .4, 2], ss(100, 100.4, t)) : C; if (t >= 101.4 && t < 102) p = mix3([cp.x + (W ? 2 : .9), cp.y + .4, 2], C, ss(101.4, 102, t)); if (t < 101) rz = (t - 100) * 14; s = W ? .55 : .38; if (inn(t, 113, 114)) fl = 0; }
    else if (t < 120) { gv.set(0, .0, .66); sheep.head.updateWorldMatrix(true, false); const N = sheep.head.localToWorld(gv).toArray(); p = mix3([W ? 2 : .8, 2.6, 1], N, ss(116, 116.7, t)); s = lerp(.45, W ? .25 : .19, ss(116, 116.7, t)); fl = 6; }
    else { const Q = t - 120; p = mix3([HM[1][0], 1.1, 2], [W ? -1.5 : -.95, W ? 2.0 : 1.62, .9], ss(0, .7, Q)); p[1] += .12 * sin(t * 4); s = W ? .55 : .4; rz = Q < .8 ? Q / .8 * 4 * PI : .1 * sin(t * 3); mo = .9; if (t > 123.4) eyeK = 2; }
    r.position.set(...p); r.scale.setScalar(s); r.rotation.set(0, ry, rz); pose(u, t, .4, mo, .25); u.wings.forEach(([w, k]) => w.rotation.y = -k * (fl ? .15 + .95 * (.5 + .5 * sin(t * fl * (fl > 9 ? 2 : 1))) : .8)); u.eyes.forEach(e => e.lash.visible = false); if (eyeK) lids(u, eyeK, t > 120); }
  // ----- hats
  HATS.forEach((h, i) => { h.visible = !(i === 1 && inn(t, 63.6, 64)) && !(i === 2 && inn(t, 44, 52)) && !(i === 2 && t >= 116); let a = hatPos(i, i, {}), sc = 1; const SWP = [2, 0, 1];
    if (inn(t, 38.3, 44)) { const q = clamp((t - 38.3 - i * .15) / .6), e = ss(0, 1, q), an = (t - 38.3) * 3.2 + i * 2.1, C = [(W ? .8 : 0) + (W ? 2.0 : 1.0) * cos(an), (W ? 2.6 : 2.0) + .45 * sin(an * 1.3 + i), .5 + .7 * sin(an)], F = mix3(a.p, C, e); let q2 = new THREE.Quaternion().setFromEuler(new THREE.Euler(sin(t * 5 + i) * .5, t * 5, cos(t * 4 + i) * .5)); const b = hatPos(i, SWP[i], {}), d = ss(0, 1, clamp((t - 41.5 - i * .15) / .5)); if (i === 2) { sc = lerp(1, 1.75, d); b.p[1] -= .36 * SC * d; b.p[2] += .05; } a = { p: mix3(F, b.p, d), q: a.q.clone().slerp(q2, e).slerp(b.q, d), s: a.s }; if (d < 1 && d > 0) a.p[1] += .4 * sin(d * PI); }
    if (i === 1 && inn(t, 64, 66.8)) { const k = back((t - 65.3) / .4), g = sm; a = { p: [HM[1][0], HM[1][1] + lift + (1.5 + .34) * SC + 2 * (1 - clamp((t - 65.0) / .4)), HM[1][2]], q: new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, .12 + sm.rotation.z)), s: SC * .85 }; h.visible = t >= 65; }
    if (i === 2 && inn(t, 43.7, 44)) h.visible = true; h.position.set(...a.p); h.quaternion.copy(a.q); h.scale.setScalar(a.s * sc); });
  prop.rotation.y = t * 4 + windK * t * 20;
  // ----- umbrella, magnifier, feather
  { const k = back((t - 22.2) / .3) * (1 - ss(27.7, 28, t)), P = piggy.root.position; show(umb, k * SC * .95); umb.position.set(P.x + .34 * SC, P.y + 2.1 * SC, P.z + .12); umb.rotation.set(.1, t * .5, -.08 + .05 * sin(t * PI)); }
  { const k = back((t - 80) / .3) * (1 - ss(81.8, 82, t)); show(mag, k * SC * 1.1); if (mag.visible) { const P = piggy.root.position, dn = ss(80.9, 81.2, t); mag.position.set(P.x + (.21 + .04 * sin(t * PI * 2)) * SC, P.y + lerp(1.22, 1.0, dn) * SC, P.z + .86 * SC); mag.rotation.set(0, 0, -.25); mag.eye.ro.rotation.set(lerp(-.35, .35, dn), .3 * sin(t * 5), 0); mag.eye.g.rotation.z = .25; } }
  { feather.visible = inn(t, 77.6, 80.2); if (feather.visible) { const q = (t - 77.6) / 2.6; feather.position.set(cp.x + (W ? .75 : .6) * sin(q * 8) + .1, cp.y + 1.1 - q * 2.1, 1.0); feather.rotation.set(0, 0, .9 * cos(q * 8)); feather.scale.setScalar(W ? .8 : .7); } }
  // ----- weather
  const RW = W ? 6.5 : 2.4; pud.forEach((p, i) => { const k = ss(20.8, 22.6, t) * (1 - ss(30, 33.5, t)); p.visible = k > .01; const [, , a, b] = PUD[i], w = 1 + .02 * sin(t * PI * 4 + i); p.scale.set(a * k * w, 1, b * k * w); });
  drops.visible = rainK > .01; if (drops.visible) { drops.D.forEach(([x, z, f, s], i) => { const L = .75, q = ((t / L * s + f) % 1), y = lerp(5.4, 0, q); o3.position.set(x * RW, y, z); o3.rotation.set(0, 0, 0); const v = i / 260 < rainK && (t - 20.1 > q * .7 || t > 21) ? 1 : 0; o3.scale.set(.022 * v, .13 * v, .022 * v); o3.updateMatrix(); drops.setMatrixAt(i, o3.matrix); }); drops.instanceMatrix.needsUpdate = true; }
  rings.visible = rainK > .3; if (rings.visible) { rings.D.forEach(([x, z, f, g], i) => { const q = (t * 1.8 + f) % 1, n = Math.floor(t * 1.8 + f), p = PUD[i % 3], in1 = i < 24; const X = in1 ? p[0] + p[2] * .75 * sin(n * 7.3 + i) : ((x * 7 + n * 1.37) % 2 - 1) * RW * .9, Z = in1 ? p[1] + p[3] * .7 * cos(n * 5.1 + i) : z; o3.position.set(X, gh(X, Z) + (in1 ? .04 : .2), Z); o3.rotation.set(0, 0, 0); o3.scale.set(.16 * q, .1 * (1 - q) + .001, .1 * q); o3.updateMatrix(); rings.setMatrixAt(i, o3.matrix); }); rings.instanceMatrix.needsUpdate = true; }
  if (inn(t, 26.2, 27.9)) { const P = puppy.root.position; dust.at(((t - 26.2) % .85) * 1.6, P.x, P.y + .4, P.z + .3); }
  flakes.visible = snowK > .01; if (flakes.visible) { flakes.D.forEach(([x, z, f, s, h], i) => { const q = (t * .28 + f) % 1; o3.position.set(x * RW + .25 * sin(t * 1.5 + h), lerp(5.6, 0, q), z); const v = i / 260 < snowK && (t > 62.5 || t - 60 > q * 2) ? s : 0; o3.scale.setScalar(v); o3.updateMatrix(); flakes.setMatrixAt(i, o3.matrix); }); flakes.instanceMatrix.needsUpdate = true; }
  leaves.visible = windK > .02; if (leaves.visible) { leaves.D.forEach(([f, y, z, s, h], i) => { const q = (t * .75 * s + f) % 1; o3.position.set(lerp(-RW, RW, q), .3 + y * 3.2 + .3 * sin(q * 12 + h), z); o3.rotation.set(t * 7 + h, t * 5, h); const v = .1 * windK; o3.scale.set(v, v * .25, v * .6); o3.updateMatrix(); leaves.setMatrixAt(i, o3.matrix); }); leaves.instanceMatrix.needsUpdate = true; }
  gusts.forEach(g => { const [f, y, z, s, fl] = g.D, q = (t * .8 * s + f) % 1; g.visible = windK > .05; g.position.set(lerp(-RW * 1.1, RW * 1.1, q), .5 + y * 3.2, z); g.scale.set(s * (W ? 1 : .6), s * fl * (W ? 1 : .6), 1); g.material.opacity = .75 * windK * sin(q * PI); });
  { const go = inn(t, 68.6, 72.4); tears.visible = go; if (go) { tears.D.forEach(([k, f], i) => { const q = (t * 1.1 + f * 1) % 1; gv.set(k * (.36 + .3 * q), .02 - .2 * q, .6 + .1 * q); cloud.head.localToWorld(gv); o3.position.set(gv.x, gv.y - 1.5 * q * q, gv.z); o3.rotation.set(0, 0, 0); const s = .062 * ss(0, .15, q) * (1 - ss(.85, 1, q)); o3.scale.set(s, s * 1.3, s); o3.updateMatrix(); tears.setMatrixAt(i, o3.matrix); }); tears.instanceMatrix.needsUpdate = true; } }
  // ----- snowman
  { const on1 = inn(t, 62, 66.8); sm.visible = on1; if (on1) { const P = piggy.root.position, k = ss(62.2, 63.8, t); const kk = clamp((t - 62) / 1.7); sm.position.set(t < 64 ? HM[1][0] + (W ? .55 : .3) * sin(kk * PI * 2) : HM[1][0], HM[1][1] + lift + (t < 64 ? .45 * sin(kk * PI * 2) ** 2 : 0), HM[1][2]); sm.scale.setScalar(SC); const roll = t < 64; smB.position.y = .62; smB.scale.set(.7, .66, .66).multiplyScalar(lerp(.02, 1.3, k) * (t < 64 ? 1 : lerp(1.3, 1, ss(64, 64.2, t)) / 1.3)); if (t >= 64) smB.scale.set(.7, .66, .66).multiplyScalar(lerp(1.3, 1, ss(64, 64.2, t))); sm.children.forEach(c => { if (c !== smB) c.visible = t >= 64.2; }); const h = clamp((t - 64.1) / .35); smH.position.y = 1.5 + 2.2 * (1 - h * h); const hq = clamp((t - 64.7) / .3); carrot.visible = hq > 0; carrot.position.set(0, 1.47, .62 + 1.2 * (1 - hq)); sm.children.slice(3).forEach(c => c.visible = t >= 64.9);
      const sh = ss(66, 66.4, t); sm.rotation.z = .05 * sin(t * 40) * sh; smH.coal.visible = t < 66.1; smH.eyes.visible = t >= 66.1; } if (inn(t, 66.8, 68.4)) { const P = HM[1]; dust2.at(t - 66.8, P[0], P[1] + .6, P[2] + .2); dust.at(t - 66.8, P[0], P[1] + 1, P[2] + .2); } }
  // ----- rainbow
  { const k = ss(100.05, 101.2, t); rbow.forEach((q, i) => { q.visible = k > .01; q.geometry.setDrawRange(0, Math.floor(90 * clamp(k * 1.15 - (i >> 1) * .025)) * 72); }); }
  // ----- wool becomes baby clouds
  wool.visible = inn(t, 120.03, 122.5); const KP = W ? [[-1.9, 3.55, -.2], [2.35, 2.6, .2], [1.9, 3.75, -.3]] : [[-1.05, 3.1, -.2], [1.05, 1.65, .3], [1.05, 3.15, -.3]]; if (wool.visible) { const q = t - 120.03, P = sheep.root.position; wool.D.forEach(([x, y, z, s, g], i) => { const v = 1 - Math.exp(-q * 3.2), a = [P.x + x * 1.9 * v, P.y + .7 + y * 1.5 * v + .1 * sin(t * 3 + i), P.z + z * .9 * v + .2], e = ss(.9, 1.7, q), K = KP[g]; const p = mix3(a, [K[0] + x * .3, K[1] + y * .15, K[2]], e); o3.position.set(...p); o3.rotation.set(0, 0, 0); o3.scale.setScalar(s * SC * 1.1 * (1 - ss(1.8, 2.2, q))); o3.updateMatrix(); wool.setMatrixAt(i, o3.matrix); }); wool.instanceMatrix.needsUpdate = true; }
  kids.forEach((u, i) => { const k = back((t - 121.6 - i * .12) / .35); u.root.visible = t > 121.6 + i * .12; const K = KP[i]; u.root.position.set(K[0], K[1] + .08 * sin(t * 3 + i), K[2]); u.root.scale.setScalar(Math.max(.01, k * (W ? .42 : .3))); u.root.rotation.set(0, 0, .15 * sin(t * PI * 2 + i)); pose(u, t, i * .3, .9, .8); u.o.visible = u.frown.visible = false; u.eyes.forEach(e => e.lash.visible = false); u.arms.forEach(q => q.p.rotation.z = q.side * (2.2 + .4 * sin(t * PI * 4))); });
  if (inn(t, 84, 85.7)) conf.at(t - 84, cp.x, cp.y + .4, .4); if (inn(t, 115.4, 117)) conf.at(t - 115.4, 0, 1.2, .6); if (inn(t, 120.03, 121)) dust2.at(t - 120.03, 0, .8, 1.6);
  zz.forEach((q, i) => { const k = ((t - 88.6) * .7 + i / 3) % 1; q.visible = inn(t, 88.6 + i * .3, 90); const P = bf.root.position; q.position.set(P.x + .3 + k * .4, P.y + .25 + k * .7, P.z + .3); q.scale.setScalar(.3 * sin(k * PI)); });
  // ----- camera
  const c = cams.find(c => t >= c[0] && t < c[1]) || cams[cams.length - 1], q = ss(0, 1, clamp((t - c[0]) / (c[1] - c[0]))), A = W ? mix3(c[2], c[3], q) : mix3(c[4], c[5], q); A[0] += sw * .4; const sh = since < .6 ? .06 * (1 - since / .6) : inn(t, 120, 120.5) ? .06 : 0; setCam(A[0] + sh * sin(t * 70), A[1] + sh * cos(t * 63), ...A.slice(2));
}
// [a, b, wide from, wide to, upright from, upright to]  each = camera x y z, look at x y z
const U = [0, 2.1, 10.2, 0, 2.0, 0], U2 = [0, 2.0, 9.6, 0, 2.05, 0];
cam(0, 4, [0, 1.7, 10.4, 0, 1.75, 0], [0, 1.7, 9.6, 0, 1.6, 0], U, U2);
cam(4, 6, [.5, 2.9, 6.4, .1, 2.75, 0], [.2, 2.9, 5.6, .1, 2.75, 0], [.2, 2.9, 7.6, 0, 2.9, 0], [0, 2.9, 7.0, 0, 2.95, 0]);
cam(6, 8, [-.8, 1.5, 7.2, -.4, .85, .7], [.6, 1.5, 6.8, .4, .85, .7], U, U2);
cam(8, 10, [.4, 2.9, 5.2, .1, 2.7, 0], [.1, 2.9, 4.2, 0, 2.7, 0], [0, 2.9, 7, 0, 2.95, 0], [0, 2.9, 5.8, 0, 2.95, 0]);
cam(10, 12, [0, 1.6, 8.6, 0, 1.4, 0], [0, 1.6, 7.6, 0, 1.4, 0], U, U2);
cam(12, 14, [-1, 1.7, 9.8, 0, 1.95, 0], [1, 1.7, 9.5, 0, 1.95, 0], U, U2);
cam(14, 16, [1.4, 1.5, 6.6, .6, .95, .7], [.6, 1.5, 6.4, .3, .95, .7], U, U2);
cam(16, 18, [0, 2.8, 5.8, 0, 2.7, 0], [0, 2.8, 4.8, 0, 2.7, 0], [0, 2.9, 7, 0, 2.95, 0], [0, 2.9, 6.2, 0, 2.95, 0]);
cam(18, 20, [0, 1.8, 9.2, 0, 1.6, 0], [0, 2.0, 7.6, 0, 1.9, 0], U, U2);
cam(20, 22, [0, 1.9, 9.6, 0, 2.6, 0], [0, 1.7, 10.0, 0, 2.35, 0], U2, U);
cam(22, 24, [-.8, 1.5, 7.8, 0, .95, .6], [.6, 1.5, 7.4, 0, .95, .6], U, U2);
cam(24, 26, [0, 1.8, 9.6, 0, 1.6, 0], [0, 1.8, 9, 0, 1.5, 0], U, U2);
cam(26, 28, [-1.8, 1.4, 6.0, -1.4, .95, .6], [-1.5, 1.4, 6.6, -1.1, .95, .6], [-.4, 1.8, 8, -.3, 1.4, 0], [-.3, 1.8, 8.4, -.2, 1.4, 0]);
cam(28, 30, [1.2, 1.6, 9.8, 0, 1.95, 0], [-.6, 1.7, 9.5, 0, 1.95, 0], U, U2);
cam(30, 32, [-1.6, 1.5, 6.4, -.6, 1.0, .7], [-.6, 1.5, 6.6, -.2, 1.0, .7], U, U2);
cam(32, 34, [-.5, 2.8, 5.6, 0, 2.7, 0], [0, 2.8, 4.8, 0, 2.7, 0], [0, 2.9, 7, 0, 2.95, 0], [0, 2.9, 6.2, 0, 2.95, 0]);
cam(34, 36, [0, 1.8, 9.6, 0, 1.6, 0], [-.4, 1.9, 9.0, -.2, 1.65, 0], U, U2);
cam(36, 38, [-.3, 1.8, 9.6, -.2, 2.5, 0], [.2, 1.8, 10.0, 0, 2.2, 0], U2, U);
cam(38, 40, [1, 1.5, 8.6, .8, 1.35, .5], [.6, 1.5, 9.0, .6, 1.45, .5], U, U2);
cam(40, 42, [.4, 1.3, 9.4, .4, 1.7, 0], [.8, 1.4, 9.0, .6, 1.6, 0], U, U2);
cam(42, 44, [.6, 1.4, 7.0, .75, .95, .7], [.8, 1.4, 6.0, .75, .95, .7], [0, 1.9, 8.8, 0, 1.5, 0], [0, 1.8, 8.0, 0, 1.4, 0]);
cam(44, 46, [0, 2.3, 9.2, 0, 1.7, 0], [0, 1.8, 7.6, 0, 1.25, .5], U, U2);
cam(46, 48, [.5, 1.5, 6.4, 0, .9, 1], [-.3, 1.5, 6.0, 0, .9, 1], [0, 1.9, 8.8, 0, 1.5, 0], [0, 1.8, 8.2, 0, 1.4, 0]);
cam(48, 50, [0, 1.8, 9, 0, 1.6, 0], [0, 1.7, 8.6, 0, 1.55, 0], U, U2);
cam(50, 52, [0, 1.3, 5.2, 0, .95, 1], [0, 1.4, 6.4, 0, .9, 1], [0, 1.6, 7.0, 0, 1.4, 1], [0, 1.7, 7.8, 0, 1.4, 1]);
cam(52, 54, [-1.2, 1.7, 9.6, 0, 1.6, 0], [.4, 1.7, 9.2, 0, 1.6, 0], U, U2);
cam(54, 56, [1.2, 2.2, 7.2, .1, 2.2, 0], [.4, 2.2, 6.8, 0, 2.2, 0], U, U2);
cam(56, 58, [.5, 2.8, 5.4, 0, 2.7, 0], [0, 2.8, 4.6, 0, 2.7, 0], [0, 2.9, 7, 0, 2.95, 0], [0, 2.9, 6.2, 0, 2.95, 0]);
cam(58, 60, [0, 1.6, 9.4, 0, 1.55, 0], [0, 1.9, 8.0, 0, 1.8, 0], U, U2);
cam(60, 62, [0, 1.9, 9.6, 0, 2.6, 0], [0, 1.7, 10.0, 0, 2.3, 0], U2, U);
cam(62, 64, [.4, 1.6, 7.8, 0, 1.0, .7], [0, 1.6, 7.2, 0, 1.0, .7], [0, 2, 9.4, 0, 1.6, 0], [0, 1.9, 8.8, 0, 1.5, 0]);
cam(64, 66, [-.5, 1.6, 7.6, 0, 1.0, .8], [.2, 1.6, 7.0, 0, 1.0, .8], [0, 1.9, 8.8, 0, 1.5, 0], [0, 1.8, 8.2, 0, 1.45, 0]);
cam(66, 68, [0, 1.6, 5.8, 0, 1.0, 1], [0, 1.6, 7.0, 0, 1.0, 1], [0, 1.8, 7.4, 0, 1.45, 0], [0, 1.8, 8.4, 0, 1.5, 0]);
cam(68, 70, [-.3, 2.7, 6.8, 0, 2.3, 0], [0, 2.4, 5.6, 0, 2.05, 0], [0, 2.6, 7.4, 0, 2.5, 0], [0, 2.4, 6.8, 0, 2.4, 0]);
cam(70, 72, [.6, 1.6, 8.0, 0, 1.45, 0], [.3, 1.8, 7.0, 0, 1.6, 0], [0, 2, 9, 0, 1.7, 0], [0, 2.1, 8, 0, 1.85, 0]);
cam(72, 74, [-.6, 1.6, 8.4, 0, 1.35, 0], [0, 1.6, 7.6, 0, 1.4, 0], [0, 2, 9, 0, 1.7, 0], [0, 2, 8.4, 0, 1.7, 0]);
cam(74, 76, [.4, 1.7, 7.4, 0, 1.5, 0], [0, 1.7, 8.6, 0, 1.45, 0], [0, 2, 8.4, 0, 1.7, 0], [0, 2, 9, 0, 1.7, 0]);
cam(76, 78, [-.4, 1.7, 8.8, 0, 1.6, 0], [0, 1.5, 7.2, 0, 1.25, .5], U2, [0, 1.9, 9.0, 0, 2.0, 0]);
cam(78, 80, [.5, 2.0, 7.6, 0, 1.9, 0], [0, 1.6, 7.4, 0, 1.35, .5], U2, [0, 1.9, 9.0, 0, 2.0, 0]);
cam(80, 82, [.3, 1.4, 5.8, .1, .95, 1], [.1, 1.4, 5.0, .1, .9, 1], [0, 1.8, 8.6, 0, 1.95, 1], [0, 1.7, 7.9, 0, 1.85, 1]);
cam(82, 84, [0, 1.9, 8.6, 0, 1.8, 0], [.1, 3.3, 5.4, .1, 3.1, 0], [0, 2.1, 9.4, 0, 2.2, 0], [0, 2.6, 6.6, .05, 2.75, 0]);
cam(84, 86, [0, 3.2, 7.4, 0, 4.05, 0], [0, 3.0, 8.2, 0, 3.8, 0], [0, 2.6, 8.6, 0, 3.15, 0], [0, 2.5, 9.2, 0, 3.0, 0]);
cam(86, 88, [.8, 3.0, 6.0, .6, 2.95, 0], [.6, 3.0, 4.9, .7, 2.95, 0], [.1, 2.7, 7.6, .1, 2.8, 0], [.15, 2.7, 7.0, .15, 2.75, 0]);
cam(88, 90, [-.6, 2.4, 8.6, 0, 2.2, 0], [0, 3.2, 6.6, 0, 3.1, 0], [0, 2.4, 9, 0, 2.6, 0], [0, 2.7, 7.4, 0, 2.95, 0]);
cam(90, 92, [.4, 2.9, 5.4, 0, 2.75, 0], [0, 2.9, 4.1, 0, 2.75, 0], [0, 2.5, 7, 0, 2.65, 0], [0, 2.5, 5.9, 0, 2.65, 0]);
cam(92, 94, [-1, 1.7, 9.4, 0, 1.65, 0], [.8, 1.7, 9.2, 0, 1.65, 0], U, U2);
cam(94, 96, [1.2, 1.5, 6.8, .5, .95, .7], [-.4, 1.5, 6.6, -.2, .95, .7], U2, [0, 1.9, 9.0, 0, 2.05, 0]);
cam(96, 98, [-.3, 1.4, 6.0, 0, .95, 1], [0, 1.4, 5.4, 0, .95, 1], [0, 1.8, 8.8, 0, 2.0, 1], [0, 1.7, 8.1, 0, 1.9, 1]);
cam(98, 100, [0, 1.7, 9.4, 0, 1.6, 0], [0, 2.0, 8.0, 0, 1.9, 0], U, U2);
cam(100, 102, [0, 1.9, 9.6, 0, 2.6, 0], [0, 1.7, 10.8, 0, 2.2, 0], U2, U);
cam(102, 104, [-1.0, 1.6, 10.2, 0, 1.6, 0], [.6, 1.6, 9.8, 0, 1.6, 0], U, U2);
cam(104, 106, [0, 1.8, 10.2, 0, 1.75, 0], [0, 2.0, 9.6, 0, 1.95, 0], [0, 2.1, 10.6, 0, 2.1, 0], [0, 2.1, 10.0, 0, 2.05, 0]);
cam(106, 108, [0, 2.0, 9.8, .4, 1.8, 0], [.6, 1.7, 9.2, .9, 1.5, 0], [0, 2.1, 10.2, 0, 2.05, 0], U);
cam(108, 110, [0, 1.6, 8.6, 0, 1.35, 0], [0, 1.6, 8.0, 0, 1.3, 0], U, U2);
cam(110, 112, [-.8, 1.7, 9.8, 0, 1.6, 0], [.8, 1.7, 9.8, 0, 1.6, 0], U, U);
cam(112, 114, [.4, 1.5, 7.8, 0, 1.0, .7], [0, 1.5, 6.8, 0, .95, .7], U2, [0, 1.9, 9.0, 0, 2.0, 0]);
cam(114, 116, [0, 1.7, 8.6, 0, 1.4, 0], [0, 1.7, 9.6, 0, 1.6, 0], U2, U);
cam(116, 118, [.3, 1.5, 6.6, 0, .95, 1], [0, 1.4, 4.9, 0, .9, 1], [0, 1.8, 8.9, 0, 1.95, 1], [0, 1.6, 7.7, 0, 1.75, 1]);
cam(118, 120, [0, 1.4, 5.2, 0, .95, 1], [0, 1.4, 6.4, 0, 1.05, 1], [0, 1.6, 7.6, 0, 1.75, 1], [0, 1.7, 8.4, 0, 1.85, 1]);
cam(120, 122, [0, 1.5, 7.0, 0, 1.2, 1], [0, 1.5, 7.8, 0, 1.2, .8], [0, 1.8, 9.2, 0, 2.1, .5], [0, 1.8, 9.4, 0, 2.1, 0]);
cam(122, 126.1, [0, 1.7, 8.4, 0, 1.45, .5], [0, 1.8, 9.8, 0, 1.75, 0], U2, U);
start(world);
