// Shake Shake, Little Tree! A sleepy fir tree in a pot gets dressed by four friends, tries on a carrot and a sock, then meets a little star.
import { THREE, WIDE, V, B, rnd, rr, clamp, lerp, ss, back, scene, sun, hemi, rim, mat, SPH, ball, canv, THEMES, meadow, gh, irisTex, decal, ell, mouth, rig, arm, eyesOn, cheeks, feet, penguin, confetti, sung, pose, setCam, start } from '../engine/kit.js';
const PI = Math.PI, sin = Math.sin, cos = Math.cos, abs = Math.abs, on = (x, z, y = 0) => [x, gh(x, z) + y, z];
// ---------- snowy day, plus a night sky that fades in over it
meadow({ ...THEMES.snow, frost: true, tufts: 1, ground: '#f4f9ff' }, { flowers: 0, clear: 1.3 });
const n0 = scene.children.length; meadow({ ...THEMES.night, frost: true, tufts: 1, hillA: ['#8fa9dd', '#6f88c8'], hillB: ['#86a0d8', '#657ec0'], hillC: ['#9db4e6', '#7f97d2'] }, { flowers: 0 });
const extra = scene.children.slice(n0), night = extra.shift(); extra.forEach(o => scene.remove(o)); night.position.z = -12.95; night.material.transparent = true; night.renderOrder = 1;
const SNOW = mat('#ffffff', .75), GREEN = mat('#2fae68', .5), GREEN2 = mat('#259a5b', .5);
const mesh = (g, m, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(g, m); q.position.set(x, y, z); q.castShadow = q.receiveShadow = true; return q; };
// ---------- a fir tier with a wavy hem (a = part of the slope that is drawn, for the snow on top)
function tier(r, h, grow = 0, from = 0, wave = .06, n = 9) {
  const N = 90, M = 16, pos = [], idx = []; const pr = f => { const k = 1 - f; return r * (.24 + .76 * Math.pow(k, 1.15)); };
  for (let j = 0; j <= M + 3; j++) for (let i = 0; i <= N; i++) { const a = i / N * 2 * PI, w = abs(sin(a * n / 2)); let R, y;
    if (j < 3) { R = pr(from) * [.5, .86, .97][j]; y = from * h + [.1, .02, -.035][j]; } else { const f = lerp(from, 1, (j - 3) / M); R = pr(f); y = f * h; if (j === M + 3) { R = 0; y = h + .02; } }
    const f = clamp((y / h - from) / .35), k = (1 - f) ** 2; y -= wave * w * k * 1.6; R += grow + .05 * r * w * k; if (j === M + 3) { R = 0; y += grow; } pos.push(sin(a) * R, y, cos(a) * R); }
  for (let j = 0; j < M + 3; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1; idx.push(a, b, d, a, d, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const tree = rig(u => {
  const c = [0, 0, .1], s = [.66, .5, .56]; u.head.position.y = 1.08;
  const pot = new THREE.LatheGeometry([[0, 0], [.3, 0], [.34, .03], [.42, .36], [.47, .37], [.47, .47], [.4, .47], [.38, .4], [0, .4]].map(p => new THREE.Vector2(...p)), 48); u.body.add(mesh(pot, mat('#e2574c', .4)));
  u.body.add(mesh(new THREE.CylinderGeometry(.15, .18, .4, 20), mat('#8a5a33', .8), 0, .5, 0)); u.body.add(mesh(tier(1.02, .85, 0, 0, .06, 11), GREEN2, 0, .5, 0));
  u.head.add(ball(GREEN, ...c, ...s)); u.head.add(mesh(tier(.8, .85), GREEN, 0, .36, 0), mesh(tier(.8, .85, .03, .3, .09, 7), SNOW, 0, .36, 0), mesh(tier(.56, .85, 0, 0, .05, 7), GREEN, 0, .86, 0), mesh(tier(.56, .85, .03, .38, .08, 5), SNOW, 0, .86, 0));
  eyesOn(u, .235, .05, .5, .175, irisTex('#8a5a2c', '#3a2110'), '#2fae68', .16); u.mouth = mouth(u.head, c, s, 0, -.13, .2, .32); cheeks(u, c, s, .44, -.13, '#ff8d8d', .095);
  for (const k of [-1, 1]) arm(u, k, .66, 1.02, .12, GREEN, .3, .13);
});
const tip = new THREE.Object3D(); tip.position.y = 1.68; tree.head.add(tip);
// ---------- friends
const scarf = (u, col) => { const m = mat(col, .8), t = mesh(new THREE.TorusGeometry(.4, .1, 14, 40), m, 0, .6, .03); t.rotation.x = PI / 2 - .12; u.body.add(t); const e = ball(m, .2, .42, .43, .085, .17, .05, .8); e.rotation.z = .2; u.body.add(e); };
const deer = rig(u => {
  const col = '#b5733c', M = mat(col, .55), cream = mat('#ffe7c2', .6), c = [0, 0, 0], s = [.57, .54, .53], sn = [0, -.2, .3], sr = [.33, .24, .32]; u.head.position.y = 1; u.body.add(ball(M, 0, .43, 0, .46, .43, .42), ball(cream, 0, .4, .1, .34, .34, .35)); u.head.add(ball(M, ...c, ...s), ball(cream, ...sn, ...sr), ball('#4a2b22', 0, -.08, .6, .085, .06, .05, .2));
  for (const k of [-1, 1]) { const e = ball(M, .6 * k, .26, -.05, .24, .11, .07); e.rotation.z = .3 * k; const e2 = ball('#ffc7b0', .61 * k, .255, .0, .17, .065, .045); e2.rotation.z = .3 * k; u.head.add(e, e2);
    const A = mat('#ecc98d', .6), cap = (x, y, l, r) => { const q = mesh(new THREE.CapsuleGeometry(.045, l, 6, 14), A, x * k, y, -.05); q.rotation.z = r * k; u.head.add(q); }; cap(.24, .66, .34, -.25); cap(.36, .74, .17, -1.0); cap(.2, .84, .14, .5);
    u.head.add(decal(ell(.2 * k, .36, .055, .04), c, s, .005, cream)); }
  eyesOn(u, .235, .08, .37, .17, irisTex('#7a4a22', '#2f1a0e'), col); u.mouth = mouth(u.head, sn, sr, 0, -.23, .14, .11); cheeks(u, c, s, .43, -.13, '#ff9a7a', .085); for (const k of [-1, 1]) arm(u, k, .41, .62, .06, M, .22, .12); feet(u, '#5a3524'); scarf(u, '#ffd21f');
});
const fox = rig(u => {
  const col = '#ff8a2b', M = mat(col, .5), W = mat('#fffaf0', .6), c = [0, 0, 0], s = [.6, .53, .53], sn = [0, -.19, .34], sr = [.24, .17, .3]; u.head.position.y = .98; u.body.add(ball(M, 0, .43, 0, .45, .42, .41), ball(W, 0, .4, .1, .33, .33, .34)); u.head.add(ball(M, ...c, ...s), ball(W, ...sn, ...sr), ball('#2b1d22', 0, -.11, .63, .07, .055, .05, .2));
  for (const k of [-1, 1]) { u.head.add(decal(ell(.33 * k, -.2, .24, .2), c, s, .005, W)); const e = mesh(new THREE.ConeGeometry(.19, .42, 24), M, .36 * k, .52, 0); e.rotation.z = -.3 * k; e.scale.z = .6; const f = mesh(new THREE.ConeGeometry(.11, .27, 20), mat('#5a2d20', .7), .365 * k, .5, .075); f.rotation.z = -.3 * k; f.scale.z = .5; u.head.add(e, f); }
  const tl = new THREE.Group(); tl.position.set(0, .3, -.3); const a = ball(M, .32, .22, -.12, .22, .34, .2), b = ball(W, .46, .5, -.13, .15, .2, .14); a.rotation.z = -.55; b.rotation.z = -.4; tl.add(a, b); u.body.add(tl); u.tail = tl;
  eyesOn(u, .235, .08, .38, .17, irisTex('#5fce62', '#1f5f35'), col); u.mouth = mouth(u.head, sn, sr, 0, -.21, .12, .1); cheeks(u, c, s, .45, -.1, '#ff6f5a', .08); for (const k of [-1, 1]) arm(u, k, .41, .62, .06, M, .22, .12); feet(u, '#7a3a20'); scarf(u, '#e8323c');
});
const bunny = rig(u => {
  const col = '#ffd3e4', M = mat(col, .6), W = mat('#ffffff', .6), P = mat('#ff8fba', .6), c = [0, 0, 0], s = [.58, .54, .53], sn = [0, -.17, .4], sr = [.2, .14, .17]; u.head.position.y = .98; u.body.add(ball(M, 0, .43, 0, .46, .43, .42), ball(W, 0, .4, .1, .34, .34, .35), ball(W, 0, .3, -.42, .16)); u.head.add(ball(M, ...c, ...s), ball(W, ...sn, ...sr), ball(P, 0, -.1, .56, .06, .045, .04, .3));
  u.ears = []; for (const k of [-1, 1]) { const g = new THREE.Group(); g.position.set(.2 * k, .42, -.02); const e = ball(M, 0, .36, 0, .13, .42, .08), f = ball(P, 0, .36, .045, .075, .31, .05); g.add(e, f); u.head.add(g); u.ears.push([g, k]); }
  eyesOn(u, .235, .07, .38, .175, irisTex('#b06bff', '#4b2390'), col); u.mouth = mouth(u.head, c, [.58, .54, .55], 0, -.27, .12, .12); cheeks(u, c, s, .43, -.14, '#ff6fa8', .09); for (const k of [-1, 1]) arm(u, k, .41, .62, .06, M, .22, .12); feet(u, W, .2, .24); scarf(u, '#9b5cf0');
});
const peng = penguin(); scarf(peng, '#ffb02e');
const star = rig(u => {
  const sh = new THREE.Shape(), P = []; for (let i = 0; i < 10; i++) { const a = PI / 2 + i * PI / 5, r = i % 2 ? .25 : .46; P.push([cos(a) * r, sin(a) * r]); } const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], m0 = mid(P[9], P[0]); sh.moveTo(...m0); P.forEach((p, i) => sh.quadraticCurveTo(...p, ...mid(p, P[(i + 1) % 10])));
  const g = new THREE.ExtrudeGeometry(sh, { depth: .08, bevelEnabled: true, bevelSize: .09, bevelThickness: .11, bevelSegments: 8, curveSegments: 10 }); g.translate(0, 0, -.04); const M = mat('#ffd21f', .35, { emissive: '#ffae00', emissiveIntensity: .3 }); u.mat = M; u.head.position.y = .46; u.head.add(mesh(g, M)); const c = [0, 0, .02], s = [.33, .3, .21]; u.head.add(ball(M, ...c, ...s));
  eyesOn(u, .125, .04, .15, .1, irisTex('#6a4bff', '#2a1a7a'), '#ffd21f', .15); u.mouth = mouth(u.head, c, s, 0, -.085, .09, .09); cheeks(u, c, s, .235, -.06, '#ff7a5a', .045);
});
const friends = { deer, fox, peng, bunny }, FR = [deer, fox, peng, bunny], SIDE = [-1, 1, -1, 1], SC = WIDE ? .84 : .62;
FR.forEach(u => { u.hat = ball(SNOW, 0, .55, 0, .36, .16, .33); u.hat.add(ball(SNOW, .3, .5, .1, .5, .9, .5)); u.head.add(u.hat); });
const home = WIDE ? [on(-2.05, .7), on(2.05, .7), on(-3.45, .1), on(3.45, .1)] : [on(-1.02, .95), on(.4, 1.75), on(-.4, 1.75), on(1.02, .95)], F = (s, i = 0) => WIDE ? on((i > 1 ? 1.0 : 1.2) * s, 1.9) : on(.62 * s, 1.95);
// ---------- things to hang on the tree
const GOLD = mat('#ffc61a', .22, { metalness: .35 });
const mk = { bell() { const g = new THREE.Group(); g.add(mesh(new THREE.LatheGeometry([[0, .17], [.07, .16], [.12, .1], [.135, 0], [.16, -.09], [.21, -.15], [.2, -.175], [0, -.15]].map(p => new THREE.Vector2(...p)).reverse(), 40), GOLD), ball(GOLD, 0, -.19, 0, .06), ball(GOLD, 0, .19, 0, .04)); return g; },
  ball() { const g = new THREE.Group(); g.add(ball('#e81e2c', 0, 0, 0, .17, .17, .17, .12), mesh(new THREE.CylinderGeometry(.05, .05, .06, 16), GOLD, 0, .18, 0)); return g; },
  mitten() { const g = new THREE.Group(), M = mat('#2476f2', .75), t = ball(M, .14, -.07, .01, .05, .1, .05, .75); t.rotation.z = .75; g.add(ball(M, 0, -.08, 0, .13, .19, .08, .75), t, mesh(new THREE.CylinderGeometry(.095, .1, .11, 28), mat('#ffffff', .8), 0, .11, 0), ball('#8fc0ff', 0, .12, .1, .03)); return g; },
  bow() { const g = new THREE.Group(), M = mat('#ff5fa2', .4); for (const k of [-1, 1]) { const a = ball(M, .13 * k, .02, 0, .13, .09, .06); a.rotation.z = .3 * k; const b = ball(M, .07 * k, -.13, 0, .04, .12, .03); b.rotation.z = .35 * k; g.add(a, b); } g.add(ball('#ff86ba', 0, 0, .03, .055)); return g; } };
const spots = [['bell', 'head', 0, .66, .8]], add = (k, p, list) => list.forEach(([a, y, r]) => spots.push([k, p, a, y, r])); spots[0] = ['bell', 'head', 0, .8, .56]; add('ball', 'head', [[-.85, .3, .8], [.85, .3, .8]]); add('mitten', 'body', [[-.75, .52, 1.0], [0, .5, 1.02], [.75, .52, 1.0]]); add('bow', 'head', [[-.75, .92, .5], [.75, .92, .5]]); add('bow', 'body', [[-1.35, .72, .9], [1.35, .72, .9]]);
const orn = spots.map(([k, p, a, y, r]) => { const m = mk[k](), f = mk[k](); m.position.set(sin(a) * r, y, cos(a) * r); m.rotation.y = a; tree[p].add(m); scene.add(f); return { k, m, f, a }; }); const GROUP = [[0], [1, 2], [3, 4, 5], [6, 7, 8, 9]], S0 = [6, 12, 22, 28];
// fairy lights
const bulbs = [['body', .5, 1.02, .85, 16], ['head', .36, .8, .85, 13], ['head', .86, .56, .85, 9]].flatMap(([p, y, r, h, n], T) => [0, 1].map(row => { const N = n - row * 4, im = new THREE.InstancedMesh(new THREE.SphereGeometry(.06, 12, 10), new THREE.MeshBasicMaterial({ color: '#fff', toneMapped: false }), N), o = new THREE.Object3D(); for (let i = 0; i < N; i++) { const f = row ? .42 : .07, a = (i + row * .5 + .25) / N * 2 * PI, R = r * (.24 + .76 * Math.pow(1 - f, 1.15)) + .045; o.position.set(sin(a) * R, y + h * f, cos(a) * R); o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, new THREE.Color('#fff')); } im.frustumCulled = false; tree[p].add(im); return { im, N, T: T * 2 + row }; }));
const LC = ['#ff4b5c', '#ffd21f', '#4be07a', '#4bb4ff', '#ff7fd0'].map(c => new THREE.Color(c)), tc = new THREE.Color();
// carrot and sock
const carrot = new THREE.Group(); { const g = new THREE.LatheGeometry([[0, -.36], [.03, -.34], [.09, -.1], [.13, .1], [.12, .19], [.06, .23], [0, .23]].map(p => new THREE.Vector2(...p)), 28); carrot.add(mesh(g, mat('#ff7a1a', .5))); for (const r of [-.45, 0, .45]) { const q = ball('#3fc65a', sin(-r) * .13, .34, 0, .04, .15, .04); q.rotation.z = r; carrot.add(q); } scene.add(carrot); }
const sock = new THREE.Group(); { const A = mat('#8fd14a', .8), Bm = mat('#7a4bd0', .8); for (let i = 0; i < 6; i++) sock.add(mesh(new THREE.CylinderGeometry(.115, .115, .075, 24), i % 2 ? A : Bm, 0, .05 + i * .07, 0)); sock.add(ball(Bm, 0, 0, 0, .13), ball(A, .12, -.03, 0, .15, .11, .115), ball(Bm, .24, -.04, 0, .1, .095, .1), mesh(new THREE.TorusGeometry(.115, .035, 10, 24).rotateX(PI / 2), Bm, 0, .46, 0)); scene.add(sock); }
const stink = [0, 1, 2, 3, 4, 5].map(i => { const q = new THREE.Mesh(SPH, new THREE.MeshBasicMaterial({ color: '#9bd84a', transparent: true, opacity: .6 })); scene.add(q); return q; });
// ---------- snow: falling flakes, puffs, little firs, a cabin, presents
const FN = WIDE ? 330 : 200, fl = new THREE.InstancedMesh(new THREE.SphereGeometry(.026, 8, 6), new THREE.MeshBasicMaterial({ color: '#fff', toneMapped: false }), FN), fd = [...Array(FN)].map(() => [rr(-1, 1) * (WIDE ? 6.5 : 3), rr(0, 6.5), rr(-6, 3.4), rr(.35, .8), rr(0, 6), rr(.6, 1.5)]), o3 = new THREE.Object3D(); fl.frustumCulled = false; scene.add(fl);
const conf = confetti(150), puff = confetti(110), puff2 = confetti(60); for (const p of [puff, puff2]) for (let i = 0; i < p.mesh.count; i++) p.mesh.setColorAt(i, tc.set('#ffffff'));
const firG = [tier(.8, .9, 0, 0, .05), tier(.6, .8, 0, 0, .05), tier(.4, .7, 0, 0, .04)], firS = [tier(.8, .9, .03, .35, .09), tier(.6, .8, .03, .35, .08), tier(.4, .7, .03, .35, .06)], FM = mat('#4fa98c', .7);
const fir = (x, z, s) => { const g = new THREE.Group(); [.25, .8, 1.3].forEach((y, i) => g.add(mesh(firG[i], FM, 0, y, 0), mesh(firS[i], SNOW, 0, y, 0))); g.add(mesh(new THREE.CylinderGeometry(.1, .12, .4, 12), mat('#8a5a33', .8), 0, .15, 0)); g.position.set(...on(x, z)); g.scale.setScalar(s); g.rotation.y = x * 7; scene.add(g); };
(WIDE ? [[-6.6, -4.6, 1.35], [-2.9, -5.4, 1.1], [2.7, -5.6, 1.0], [4.4, -4.6, 1.45], [6.6, -4.9, 1.2], [-7.6, -3, 1]] : [[2.4, -5, 1.2], [1.4, -6, .9], [-.6, -6.2, .8], [-3.2, -4.6, 1.1]]).forEach(a => fir(...a));
const winM = new THREE.MeshBasicMaterial({ color: '#ffd98a', toneMapped: false }); { const g = new THREE.Group(), L = mat('#b7743f', .8); for (let i = 0; i < 6; i++) { const q = mesh(new THREE.CylinderGeometry(.13, .13, 2.2, 14).rotateZ(PI / 2), L, 0, .13 + i * .23, .7); g.add(q); } g.add(mesh(new THREE.BoxGeometry(2, 1.4, 1.4), L, 0, .7, 0));
  const r = new THREE.Shape(); r.moveTo(-1.4, 1.3); r.lineTo(0, 2.35); r.lineTo(1.4, 1.3); r.lineTo(1.3, 1.2); r.lineTo(-1.3, 1.2); const rg = new THREE.ExtrudeGeometry(r, { depth: 1.7, bevelEnabled: true, bevelSize: .08, bevelThickness: .08 }); rg.translate(0, 0, -.75); g.add(mesh(rg, SNOW)); const tri = new THREE.Shape(); tri.moveTo(-.95, 1.38); tri.lineTo(0, 2.08); tri.lineTo(.95, 1.38); const tm = mesh(new THREE.ShapeGeometry(tri), mat('#c98650', .8), 0, 0, 1.05); g.add(tm);
  g.add(mesh(new THREE.BoxGeometry(.5, .95, .1), mat('#d8443c', .6), .55, .47, .85), ball(GOLD, .4, .45, .93, .04)); for (const [x, y, w, h] of [[-.45, .75, .62, .55], [0, 1.65, .28, .28]]) { g.add(mesh(new THREE.BoxGeometry(w + .12, h + .12, .06), SNOW, x, y, y > 1 ? 1.04 : .84)); const q = new THREE.Mesh(new THREE.BoxGeometry(w, h, .08), winM); q.position.set(x, y, y > 1 ? 1.05 : .86); g.add(q, mesh(new THREE.BoxGeometry(.05, h, .1), SNOW, x, y, y > 1 ? 1.055 : .87), mesh(new THREE.BoxGeometry(w, .05, .1), SNOW, x, y, y > 1 ? 1.055 : .87)); }
  g.add(mesh(new THREE.BoxGeometry(.32, .8, .32), mat('#a4553c', .9), -.75, 2.1, 0), mesh(new THREE.BoxGeometry(.42, .12, .42), SNOW, -.75, 2.52, 0)); WIDE ? g.position.set(...on(-4.7, -5.4)) : g.position.set(...on(-1.75, -6.2)); g.rotation.y = .28; g.scale.setScalar(WIDE ? 1.1 : .85); scene.add(g); }
[[-1.25, -.75, .5, '#ff7fb0', '#ffffff'], [1.3, -.7, .55, '#4aa8ff', '#ffe14d'], [1.72, -.25, .34, '#ffc928', '#e8323c'], [-1.7, -.35, .32, '#8a5cf0', '#ffe14d']].forEach(([x, z, s, a, b]) => { const g = new THREE.Group(), R = mat(b, .4); g.add(mesh(new THREE.BoxGeometry(s, s * .85, s), mat(a, .5), 0, s * .42, 0), mesh(new THREE.BoxGeometry(s * 1.02, s * .87, s * .2), R, 0, s * .42, 0), mesh(new THREE.BoxGeometry(s * .2, s * .87, s * 1.02), R, 0, s * .42, 0)); for (const k of [-1, 1]) { const q = ball(R, .16 * s * k * 1.2, s * .95, 0, s * .2, s * .12, s * .1); q.rotation.z = .5 * k; g.add(q); } g.position.set(...on(WIDE ? x : x * .85, z)); g.rotation.y = x * .4; scene.add(g); });
// soft snow mounds
for (let i = 0; i < (WIDE ? 34 : 18); i++) { let x, zz; do { x = rr(-1, 1) * (WIDE ? 7 : 3); zz = rr(-5, 2.4); } while (Math.hypot(x, zz) < 1.7 || (abs(x) < 4.2 && zz > -.6)); const r = rr(.25, .75); scene.add(ball(SNOW, x, gh(x, zz) - .04, zz, r * 1.5, r * .3, r)); }
// glow round the star, warm light when it shines
const glow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: canv(256, 256, g => { const q = g.createRadialGradient(128, 128, 4, 128, 128, 126); q.addColorStop(0, 'rgba(255,240,170,1)'); q.addColorStop(.35, 'rgba(255,215,90,.45)'); q.addColorStop(1, 'rgba(255,200,60,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); glow.renderOrder = 3; scene.add(glow);
const lamp = new THREE.PointLight('#ffcf70', 0, 12, 1.4); scene.add(lamp);
const trail = [...Array(14)].map((_, i) => { const q = new THREE.Mesh(SPH, new THREE.MeshBasicMaterial({ color: ['#ffe98a', '#ffffff', '#ffc94a'][i % 3], toneMapped: false })); scene.add(q); return q; });
// eyes: 0 open, 1 half shut, 2 fully shut (a curved lash line appears; happy = smiling arc)
[tree, ...FR].forEach(u => u.eyes.forEach(e => { const r = e.lid.scale.x; e.lash = new THREE.Mesh(new THREE.TorusGeometry(r * .62, r * .085, 8, 24, PI * .8).rotateZ(PI * 1.1), mat('#2a1a1e', .6)); e.lash.scale.y = .62; e.lash.position.set(0, r * .1, r * .93); e.g.add(e.lash); }));
const lids = (u, k, happy) => u.eyes.forEach(e => { e.lid.rotation.x = lerp(-1.18, .12, k); if (!e.lash) return; e.lash.visible = k > 1.6; e.lash.rotation.z = happy ? PI : 0; e.lash.position.y = (happy ? -.2 : .1) * e.lid.scale.x; }), wp = V(0, 0, 0), tp = V(0, 0, 0);
const cA = { sun: new THREE.Color('#fff6e6'), hemi: new THREE.Color('#dcefff'), rim: new THREE.Color('#ffd0ee') }, cN = { sun: new THREE.Color('#aebcff'), hemi: new THREE.Color('#7f8ff0'), rim: new THREE.Color('#b08cff') };
const arc = (o, a, b, k, h) => o.position.set(lerp(a[0], b[0], k), lerp(a[1], b[1], k) + h * sin(k * PI), lerp(a[2], b[2], k));
const P0 = WIDE ? [.9, 3.9, -2.5] : [.8, 3.5, -2.5], LAND = on(0, 2.25, -.06);
const fall = k => { const a = (1 - k) * 9; return [lerp(P0[0], LAND[0], k) + sin(a) * .5 * (1 - k) * k * 3 + (WIDE ? 2.1 : 1.15) * sin(k * PI), lerp(P0[1], LAND[1], k * k * .6 + k * .4), lerp(P0[2], LAND[2], k)]; };
let up = 0; const cam = (w, h) => setCam(...(WIDE ? w : [h[0], h[1], h[2], h[3], h[4] + up, h[5]])); // up: tilts the upright camera so the top of the tree stays under the captions

function world(t) {
  const bar = t / 2, m = sung(t), sw = sin(t * .8) * .14; [conf, puff, puff2].forEach(c => c.at(-1));
  // ----- light
  const k = ss(80, 82.6, t), glowK = t >= 94 ? 1 - .25 * ss(116, 121, t) : 0; night.material.opacity = k; night.visible = k > 0; sun.color.lerpColors(cA.sun, cN.sun, k); hemi.color.lerpColors(cA.hemi, cN.hemi, k); rim.color.lerpColors(cA.rim, cN.rim, k); sun.intensity = lerp(2.0, 1.35, k); hemi.intensity = lerp(.8, .8, k); scene.environmentIntensity = lerp(.36, .24, k); winM.color.set('#ffd98a').multiplyScalar(lerp(.85, 1.05, k));
  for (let i = 0; i < FN; i++) { const [x, y, z, v, f, s] = fd[i]; o3.position.set(x + .25 * sin(t * .9 + f), ((y - t * v) % 6.5 + 6.5) % 6.5, z); o3.scale.setScalar(s); o3.updateMatrix(); fl.setMatrixAt(i, o3.matrix); } fl.instanceMatrix.needsUpdate = true;
  // ----- which dressing verse is on (6 bars each: 4 verse, 2 shake)
  let v = -1; S0.forEach((s, i) => { if (bar >= s && bar < s + 6) v = i; }); const b = v < 0 ? 0 : (t - S0[v] * 2) / B, gag = (t - 72) / B, party = t >= 96;
  // ----- tree
  const sleepy = 1 - ss(1.2, 2.4, t), nap = ss(115.5, 118, t); let shake = 0; if (v >= 0 && b >= 16 && b < 20) shake = 1; if (v >= 0 && b >= 20) shake = .35 * (1 - ss(22, 24, b)); if (bar >= 18 && bar < 20) shake = .7; if (t >= 94 && t < 95.5) shake = .5;
  tree.root.position.set(0, .0, 0); tree.root.rotation.set(0, 0, 0); tree.root.scale.setScalar(1); pose(tree, t, 0, m, lerp(party ? .75 : .55, .12, Math.max(sleepy, nap))); tree.head.rotation.y = .18 * sin(t * .7);
  if (shake) { tree.root.rotation.y = .3 * shake * sin(t * PI * 4); tree.head.rotation.z += .17 * shake * sin(t * PI * 4 + .6); tree.root.position.y += .1 * shake * abs(sin(t * PI * 4)); }
  if (v >= 0) { const s = SIDE[v]; if (b < 8) tree.head.rotation.y = .32 * s * ss(0, 1, b); else if (b < 16) tree.head.rotation.y = .25 * s * (1 - ss(11, 13, b)); }
  const gig = v >= 0 && b >= 20.3 && b < 23; lids(tree, Math.max(sleepy * 1.9, nap * 2, gig ? 2 : 0, tree.eyes[0].lid.rotation.x > -1 ? (tree.eyes[0].lid.rotation.x + 1.18) / 1.3 : 0), gig);
  let sneeze = 0; if (gag >= 0 && gag < 16) { if (gag > 4 && gag < 7.4) tree.head.rotation.y = .5 * sin((gag - 4) * PI) * ss(4, 4.4, gag); if (gag > 12 && gag < 13.5) tree.head.rotation.y = .45 * sin((gag - 12) * PI * 1.33); if (gag > 13.3) { const inh = x => ss(x - .6, x - .1, gag) * (1 - ss(x - .1, x + .08, gag)), out = x => gag < x - .05 ? 0 : Math.exp(-(gag - x) * 4) * ss(x - .05, x + .1, gag); const i = Math.max(inh(14), inh(15)), o = Math.max(out(14), out(15)); tree.head.rotation.x = -.22 * i + .42 * o; tree.root.scale.set(1 + .05 * i, 1 + .06 * i - .1 * o, 1 + .05 * i); lids(tree, Math.max(i * .8, o > .25 ? 2 : o), true); sneeze = o; } }
  if (t >= 86 && t < 90) tree.head.rotation.x = .16 * ss(86, 86.6, t); if (t >= 92 && t < 94) { const c = ((t - 92) / B) % 1; tree.root.scale.set(1 + .03 * (1 - c), 1 - .06 * Math.exp(-c * 4), 1 + .03 * (1 - c)); }
  tree.root.updateMatrixWorld(true); tip.getWorldPosition(tp);
  // ----- friends
  const f = i => FR[i]; FR.forEach((u, i) => {
    const H = home[i], s = SIDE[i], G = F(s, i), inn = 7 + .5 * [0, 1, 2, 3][i]; u.root.visible = t >= inn; u.root.scale.setScalar(SC); u.root.rotation.set(0, -H[0] * .09, 0); u.root.position.set(...H); u.hat.visible = false; let en = .7, mo = m, act = v === i;
    if (t < inn + .7) { const q = clamp((t - inn) / .7); arc(u.root, [H[0] * 1.2 + s * 3.5, H[1], H[2]], H, q, .9); }
    if (act) { const q = ss(0, .9, b), r = ss(22.9, 24, b); if (r > 0) { arc(u.root, G, H, r, .7); } else arc(u.root, H, G, q, .8); u.root.rotation.y = lerp(-H[0] * .09, b > 8 && b < 16 ? -s * 2.3 * ss(8, 8.6, b) * (1 - ss(14, 15, b)) : 0, q); en = 1.1;
      if (i === 0 && b > 7.5 && b < 10.5) u.root.position.y += .95 * sin((b - 7.5) / 3 * PI); if (i === 1 && b < 8) u.root.rotation.y += .35 * sin(b * PI / 2); if (i === 2 && b >= 4 && b < 8) { u.root.rotation.z = .16 * sin(b * PI); }
      if (i === 2 && b >= 8 && b < 13) { u.root.position.x += .5 * sin((b - 8) / 5 * 2 * PI); } if (i === 3 && b >= 4 && b < 14) u.root.position.y += .3 * abs(sin(b * PI)); if (i === 3 && b >= 8 && b < 13) u.root.rotation.y = (b - 8) / 5 * 2 * PI;
      if (b >= 19.4) { u.hat.visible = b < 23.2; const z = clamp((b - 19.4) / .8); u.hat.position.y = lerp(2.6, .53, z * z); if (b > 20.2) { const w = Math.exp(-(b - 20.2) * 3); u.root.scale.set(SC * (1 + .14 * w), SC * (1 - .2 * w), SC * (1 + .14 * w)); u.hat.rotation.z = .1 * sin(b * PI); } } }
    else if (v >= 0) { mo = b >= 16 ? m : .1; en = b >= 16 ? 1 : .55; }
    if (i === 3) { if (gag > -.2 && gag < 8) { const q = ss(-.2, .5, gag), r = ss(7.3, 8, gag); r ? arc(u.root, G, H, r, .5) : arc(u.root, H, G, q, .7); } } if (i === 2) { if (gag > 7.6 && gag < 16) { const q = ss(7.6, 8.4, gag), r = ss(12, 12.8, gag); r ? arc(u.root, G, H, r, .5) : arc(u.root, H, G, q, .7); } }
    if (sneeze > .02 || (gag > 14 && gag < 16.5)) { const q = gag > 16 ? 1 - ss(16, 16.5, gag) : 1; u.root.rotation.x = -.3 * sneeze * q; u.root.position.z += .25 * sneeze; mo = 1; }
    if (t >= 86 && t < 92) { const q = ss(86, 86.7, t) * (1 - ss(90.3, 90.9, t)); u.root.rotation.y = lerp(u.root.rotation.y, -Math.atan2(H[0], 2.4) * .9 + 0, q); mo = t >= 88 ? m : .8; }
    if (t >= 92 && t < 94) { const c = ((t - 92) / B) % 1; en = .2; u.root.scale.set(SC * 1.03, SC * (1 - .16 * ss(92, 93.5, t) - .05 * Math.exp(-c * 5)), SC * 1.03); } if (t >= 94 && t < 96) { u.root.position.y += .75 * abs(sin((t - 94) * PI)); en = 1.5; }
    if (t >= 96) { en = 1; let th = 0; if (t < 104) { th = ss(100, 104, t) * 2 * PI; if (t < 100) { u.root.position.y += .12 * abs(sin(t * PI * 2)); u.root.rotation.y += t >= 98 ? .5 * sin(t * PI * 2) * s : 0; } } if (!WIDE && th && th < 6.28) { u.root.position.y += .3 * abs(sin(t * PI * 2)); u.root.rotation.y = 2 * th * s; } else if (th && th < 6.28) { const x = H[0], z = H[2], X = x * cos(th) + z * sin(th), Z = -x * sin(th) + z * cos(th); u.root.position.set(X, gh(X, Z), Z); u.root.rotation.y = th + PI / 2 * sin(th / 2); } }
    if (t >= 104 && t < 112) { const s4 = Math.floor((t - 104) / 2), q = (t - 104) / 2 % 1, bb = (t - 104) / B; mo = m; en = .7; if (s4 === 0 && i === 0) { if (!WIDE) arc(u.root, H, on(-.5, 2.5), ss(0, .2, q) * (1 - ss(.85, 1, q)), 0); u.root.position.y += .45 * abs(sin(bb * PI)); en = 1.4; } if (s4 === 1 && (i === 1 || i === 3)) { const X = F(s), w = ss(0, .2, q) * (1 - ss(.85, 1, q)); arc(u.root, H, [(i === 1 ? -1 : 1) * (WIDE ? .85 : .58), X[1], 1.95], w, 0); u.root.position.y += .25 * abs(sin(bb * PI)); u.root.rotation.y = ss(.25, .8, q) * 2 * PI * s; en = 1.4; }
      if (s4 === 2 && i === 2) { const z = 2.35, x0 = WIDE ? 3.4 : 2.1; u.root.position.set(lerp(-x0, x0, q), gh(0, z) + .38 * SC, z); u.root.rotation.set(0, .15, -1.25 + .1 * sin(t * 12)); en = 1.2; } if (s4 === 3) { u.root.position.y += .5 * abs(sin(bb * PI)); en = 1.4; } }
    if (t >= 112) { const lean = ss(115.6, 117, t); u.root.rotation.z = lean * (WIDE ? .13 : .1) * s + .05 * sin(t * PI / 2) * (1 - lean); en = lerp(.8, .12, lean); }
    pose(u, t, i * .5 % 2, mo, en); u.eyes.forEach(e => e.lash.visible = false); if (u.ears) u.ears.forEach(([e, q]) => { e.rotation.z = -q * (.12 + .1 * sin(t * PI * 2 + q)); e.rotation.x = -.1 + .12 * sin(t * PI * 2); });
    if (t >= 94 && t < 96) u.arms.forEach(a => a.p.rotation.z = a.side * 2.5); if (nap) lids(u, nap * 2); if (sneeze > .3) lids(u, 2, true); if (i === 2 && t >= 108 && t < 110) u.arms.forEach(a => a.p.rotation.z = a.side * 2.3);
  });
  // ----- decorations: held by the friend, thrown, then hanging on the tree
  orn.forEach(o => { o.m.visible = o.f.visible = false; }); GROUP.forEach((ids, g) => { const bt = (t - S0[g] * 2) / B, u = FR[g], P = u.root.position; if (bt < .2) return; ids.forEach((id, j) => { const o = orn[id], thr = 9 + j, n = ids.length, off = j - (n - 1) / 2; if (bt >= thr + 1) { o.m.visible = true; const q = bt - thr - 1; o.m.scale.setScalar(1 + .8 * Math.exp(-q * 2.2) * abs(cos(q * 4))); o.m.rotation.z = (.12 + .5 * shake) * sin(t * PI * (shake ? 4 : 1) + j); return; }
      o.f.visible = true; o.f.scale.setScalar(1.25 * clamp((bt - .2) / .5)); o.f.rotation.set(0, 0, 0); const top = SC * (g === 0 ? 2.05 : g === 3 ? 2.15 : 1.75);
      let h = [P.x + off * .4 * (g === 3 ? 1.05 : 1.2) * (WIDE ? 1 : .75), P.y + top + .1 * sin(t * PI * 2 + j) - .09 * off * off, P.z + .1]; if (g === 0) o.f.rotation.z = .5 * sin(t * PI * 2);
      if (g === 1) { const r = .85, w = bt * PI / 4 + j * PI, G = F(1); if (bt < 8) h = [G[0] + r * cos(w), gh(G[0], 2.3) + .22, G[2] + .05 + .45 * sin(w)]; else h = [P.x + (j - .5) * .7, P.y + top, P.z + .2]; if (bt >= 8 && bt < 8.6) { const q = (bt - 8) / .6, w8 = 2 * PI + j * PI; h = [0, 1, 2].map(z => lerp([G[0] + r * cos(w8), .2, G[2] + .15][z], h[z], ss(0, 1, q))); } o.f.rotation.z = -bt * 2; }
      if (g === 3) o.f.rotation.z = .2 * sin(t * PI * 2 + j); o.f.position.set(...h); if (bt >= thr) { o.m.getWorldPosition(wp); const q = bt - thr; arc(o.f, h, [wp.x, wp.y, wp.z + .1], q, .7); o.f.rotation.y = q * 2 * PI; o.f.scale.setScalar(lerp(1.25, 1, q)); } }); });
  // ----- the carrot and the smelly sock try the top
  carrot.visible = gag >= -.1 && gag < 17.5; sock.visible = gag >= 7.8 && gag < 17; stink.forEach(q => q.visible = false);
  const tipA = [tp.x, tp.y + .3, tp.z], CR = WIDE ? on(.05, 1.95) : on(.0, 2.45);
  if (carrot.visible) { const P = bunny.root.position, h = [P.x, P.y + SC * 2.25, P.z]; carrot.rotation.set(0, 0, 0); carrot.scale.setScalar(1.15 * clamp((gag + .1) / .3)); if (gag < 2) { carrot.position.set(...h); carrot.rotation.z = .25 * sin(t * PI * 2); } else if (gag < 3) { arc(carrot, h, tipA, gag - 2, .8); carrot.rotation.z = (gag - 2) * 2 * PI; } else if (gag < 6.2) { carrot.position.set(...tipA); carrot.rotation.z = (.12 + .25 * ss(4, 6.2, gag)) * sin((gag - 3) * PI * 2); } else if (gag < 7) { const q = (gag - 6.2) / .8; arc(carrot, tipA, [CR[0], CR[1] + .34, CR[2]], q, .5); carrot.rotation.z = q * PI * 2 + PI * 0; } else { const q = gag - 7; carrot.position.set(CR[0], CR[1] + .22 + .12 * Math.exp(-q * 5) * abs(cos(q * 9)), CR[2]); carrot.rotation.z = .3 * Math.exp(-q * 2) * sin(q * 14); } }
  if (gag >= 7 && gag < 10) puff2.at((gag - 7) * B * 1.3, CR[0], .1, CR[2]);
  if (sock.visible) { const P = peng.root.position, h = [P.x, P.y + SC * 1.95, P.z]; sock.rotation.set(0, 0, 0); sock.scale.setScalar(1.2 * clamp((gag - 7.8) / .3)); const top = [tp.x, tp.y + .1, tp.z]; if (gag < 10) { sock.position.set(...h); sock.rotation.z = .25 * sin(t * PI * 2); } else if (gag < 11) { arc(sock, h, top, gag - 10, .8); sock.rotation.z = -(gag - 10) * 2 * PI; } else if (gag < 15) { sock.position.set(...top); sock.rotation.z = .1 * sin(gag * PI); if (gag > 14) sock.position.y += .5 * sin(clamp(gag - 14) * PI); } else { const q = (gag - 15) * B; sock.position.set(top[0] + 1.0 * q, top[1] + 4.2 * q - 2.6 * q * q, top[2] + 6.2 * q); sock.rotation.set(q * 7, 0, q * 9); }
    if (gag > 8.4 && gag < 15) stink.forEach((q, i) => { const x = (t * .7 + i / 6) % 1; q.visible = true; q.position.set(sock.position.x + (i % 2 ? .28 : -.26) + .07 * sin(x * 12 + i), sock.position.y + .35 + x * .75, sock.position.z + .05); q.scale.setScalar(.055 * sin(x * PI) + .012); q.material.opacity = .75 * (1 - x); }); }
  // ----- the little star
  const st = star; st.root.visible = t >= 81; st.root.rotation.set(0, 0, 0); let sc = WIDE ? .8 : .72, mo = m, bright = .3; trail.forEach(q => q.visible = false); glow.visible = st.root.visible;
  if (t >= 81) { let p; if (t < 84) { p = [P0[0], P0[1] + .06 * sin(t * 4), P0[2]]; sc *= .25 + .75 * back(clamp((t - 81.6) / .6)); st.root.rotation.z = .2 * sin(t * PI); mo = t > 82 ? m : .2; } else if (t < 86) { const q = clamp((t - 84) / 2); p = fall(q); st.root.rotation.z = -q * 4 * PI; mo = 1; trail.forEach((e, i) => { const z = q - .012 - i * .022; if (z < 0) return; e.visible = true; const P = fall(z); e.position.set(P[0] + .1 * sin(i * 9), P[1] + .35 + .08 * cos(i * 7), P[2] - .15); e.scale.setScalar(.075 * (1 - i / 15)); }); }
    else if (t < 90.4) { const q = t - 86, w = Math.exp(-q * 5) * cos(q * 16); p = [...LAND]; p[1] += .34 * abs(sin(clamp(q / .6) * PI)) * (q < .6 ? 1 : 0) + (t > 88 ? .1 * abs(sin(t * PI * 2)) : 0); st.root.scale.set(1, 1, 1); st.root.rotation.z = .22 * sin(q * PI) * ss(.6, 1, q); sc *= 1 - .22 * w; mo = Math.max(m, q < .5 ? .9 : 0); }
    else if (t < 91.4) { const q = t - 90.4; const h = [tp.x, tp.y - .06, tp.z]; p = [0, 1, 2].map(i => lerp(LAND[i], h[i], ss(0, 1, q))); p[1] += 1.0 * sin(q * PI); st.root.rotation.y = q * 4 * PI; } else { p = [tp.x, tp.y - .06, tp.z]; const q = t - 91.4; p[1] += .3 * Math.exp(-q * 4) * abs(sin(q * 9)); st.root.rotation.z = .1 * sin(t * PI); if (t >= 94 && t < 95) st.root.rotation.y = ss(94, 95, t) * 2 * PI; }
    st.root.position.set(...p); st.root.scale.setScalar(sc); pose(st, t, .3, mo, t < 86 && t >= 84 ? 0 : .35); bright = t >= 94 ? .3 + .12 * sin(t * PI * 2) ** 2 + (t >= 108 && t < 110 ? .1 : 0) : t < 86 ? .5 : .3; if (nap && t > 117) lids(st, t > 121.6 ? .0 : .0); st.mat.emissiveIntensity = bright;
    glow.position.set(p[0], p[1] + .46 * sc, p[2] - .25); glow.scale.setScalar(sc * (t >= 94 ? 3.6 + .5 * sin(t * PI * 2) + 5 * Math.exp(-(t - 94) * 3) : t < 82 ? 1.2 + 1.2 * sin((t - 81) * PI * 2) ** 2 : 1.9)); glow.material.opacity = t >= 94 ? .85 : .55; lamp.position.set(p[0], p[1] - .4, p[2] + 3.0); }
  lamp.intensity = t >= 94 ? glowK * (9 + 16 * Math.exp(-(t - 94) * 3)) : t >= 84 ? 1.5 : 0;
  bulbs.forEach(({ im, N, T }) => { im.visible = t >= 94; if (!im.visible) return; for (let i = 0; i < N; i++) { const j = (i + T) % 5, a = .62 + .38 * (((Math.floor(t / B) + i) % 2) ? 1 : .2 + .8 * ((t / B) % 1 < .2 ? 0 : .0)); im.setColorAt(i, tc.copy(LC[j]).multiplyScalar(nap ? lerp(a, .8, nap) : a)); } im.instanceColor.needsUpdate = true; });
  if (t >= 94) conf.at(t - 94, 0, 2.6, .6); if (t >= 110.5) conf.at(t - 110.5, 0, 2.4, .8);
  if (v >= 0 && b >= 16.4 && b < 20.4) puff.at((b - 16.4) * B, 0, 1.4, .5); if (bar >= 19 && bar < 20) puff.at(t - 38, 0, 1.4, .5); if (gag >= 14 && gag < 15) puff.at((gag - 14) * B, 0, 1.0, .9); if (gag >= 15 && gag < 18) puff2.at((gag - 15) * B, 0, 1.0, .9); if (t >= 86 && t < 87.7) puff2.at(t - 86, LAND[0], .1, LAND[2]);
  // ----- camera: [wide], [upright]
  const S = v < 0 ? 1 : SIDE[v], X = F(S, v)[0], z = (a, c) => lerp(a, c, 0);
  up = gag >= 0 && gag < 16 ? .25 : t >= 96 && t < 104 ? .28 : t >= 108 ? .28 : 0;
  if (t < 4) cam([lerp(-3.2, -.5, ss(0, 4, t)), 1.9, lerp(9.6, 7.2, ss(0, 4, t)), 0, 1.3, 0], [0, 2, 10, 0, 1.7, 0]);
  else if (t < 7) cam([lerp(.5, .1, (t - 4) / 3), 1.6, lerp(5.8, 5.3, (t - 4) / 3), 0, 1.3, 0], [0, 1.8, 7, 0, 1.8, 0]);
  else if (t < 12) cam([sw * 2, 1.8, lerp(9.0, 8.5, (t - 7) / 5), 0, 1.25, 0], [sw, 2.3, 10, 0, 1.8, 0]);
  else if (v >= 0) {
    if (b < 4) cam([X * .5, 1.45, lerp(6.5, 6.1, b / 4), X * .8, v === 1 ? .62 : .82, 1.8], [X * .5, 1.6, 7.6, X * .7, 1.4, 1.5]);
    else if (b < 8) cam([-X * .7, 1.7, lerp(7.7, 7.4, b / 8), X * .4, 1.0, .6], [0, 2, 9, X * .3, 1.7, 0]);
    else if (b < 12) cam([sw, 1.8, 8.7, 0, 1.35, 0], [0, 2.2, 10, 0, 1.8, 0]);
    else if (b < 16) cam([X * .25, 1.6, lerp(6.3, 5.9, (b - 12) / 4), X * .12, 1.3, 0], [-X * .6, 1.8, 7, 0, 1.8, 0]);
    else if (b < 20) cam([.04 * sin(t * 40), 1.7, 7.4, 0, 1.2, .2], [0, 2, 9, 0, 1.8, 0]);
    else cam([X * .35, 1.5, lerp(6.4, 6.1, (b - 20) / 4), X * .62, .95, 1.2], [X * .4, 1.8, 7.6, X * .5, 1.6, 1]); }
  else if (t < 44) cam(t < 40 ? [lerp(-2.6, -1.2, (t - 36) / 4), 1.6, 7.9, 0, 1.15, 0] : [lerp(1.0, 2.4, (t - 40) / 4), 1.6, 8.0, 0, 1.15, 0], [0, 2.2, 10, 0, 1.8, 0]);
  else if (t < 70) cam([0, 1.8, 8.5, 0, 1.3, 0], [0, 2.2, 10, 0, 1.8, 0]);
  else if (t < 72) cam([.6, 1.9, lerp(7.6, 6.7, ss(70, 72, t)), 0, lerp(1.4, 1.85, ss(70, 71.5, t)), 0], [.3, 2.2, 8, 0, 2.2, 0]);
  else if (gag < 4) cam([.5, 1.8, 8.6, .1, 1.6, 0], [.25, 2.1, lerp(10, 9.6, gag / 4), .1, 1.9, 0]);
  else if (gag < 8) cam([-.5, 1.8, lerp(8.2, 7.9, (gag - 4) / 4), 0, 1.62, .3], [-.2, 2.0, 9.3, 0, 1.75, .3]);
  else if (gag < 12) cam([-.5, 1.8, 8.8, -.1, 1.65, 0], [-.25, 2.1, lerp(10, 9.6, (gag - 8) / 4), -.1, 1.9, 0]);
  else if (gag < 16) { const q = sneeze * .05; cam([.2 + q * sin(t * 70), 1.7, lerp(8.0, 7.5, ss(12, 14, gag)) + .5 * ss(14, 14.2, gag), 0, 1.66, 0], [q * sin(t * 70), 1.9, 8.8, 0, 1.95, 0]); }
  else if (t < 82) cam([0, lerp(1.7, 1.3, ss(80, 82, t)), 8.6, lerp(0, .5, ss(80, 81.6, t)), lerp(1.4, 2.3, ss(80, 81.6, t)), 0], [0, 1.8, 9.6, 0, lerp(1.8, 2.65, ss(80, 81.6, t)), 0]);
  else if (t < 84) cam([P0[0] - .3, 3.6, lerp(1.6, 1.0, (t - 82) / 2), P0[0], P0[1] + .28, P0[2]], [P0[0] - .15, 3.8, lerp(2.0, 1.4, (t - 82) / 2), P0[0], P0[1] + .5, P0[2]]);
  else if (t < 86) cam([lerp(.5, 0, (t - 84) / 2), 1.8, 8.8, 0, lerp(2.0, 1.3, ss(84, 86, t)), 0], [0, 2.1, 10, 0, lerp(2.3, 1.8, ss(84, 86, t)), 0]);
  else if (t < 88) cam([lerp(.5, .2, (t - 86) / 2), 1.25, lerp(6.4, 5.9, (t - 86) / 2), 0, .72, 1.6], [0, 1.4, lerp(7.0, 6.6, (t - 86) / 2), 0, 1.05, 1.8]);
  else if (t < 90) cam([lerp(1.4, 1.0, (t - 88) / 2), 1.5, 6.9, 0, 1.05, .8], [.3, 1.9, 8.6, 0, 1.6, .6]);
  else if (t < 92) cam([-.5, 1.7, 8.9, 0, lerp(1.35, 1.75, ss(90.3, 91.2, t)), 0], [-.2, 2.1, 10.2, 0, lerp(1.8, 2.0, ss(90.3, 91.2, t)), 0]);
  else if (t < 94) { const q = Math.floor((t - 92) / B); cam([0, 1.8, [8.4, 7.4, 6.4, 6.4][q], 0, [1.55, 1.75, 2.0, 2.0][q], 0], [0, 2.1, [9.8, 8.6, 7.4, 7.4][q], 0, [2.0, 2.15, 2.3, 2.3][q], 0]); }
  else if (t < 96) cam([0, 1.9, lerp(9.2, 10.4, back(clamp((t - 94) / .4))), 0, 2.25, 0], [0, 2.2, lerp(9.4, 10.8, back(clamp((t - 94) / .4))), 0, 2.1, 0]);
  else if (t < 100) cam([lerp(-2.2, -.8, (t - 96) / 4), 1.7, 9.1, 0, 1.5, 0], [lerp(-1.0, -.3, (t - 96) / 4), 2.1, 10.3, 0, 1.85, 0]);
  else if (t < 104) cam([lerp(1.8, .6, (t - 100) / 4), 2.5, 9.6, 0, 1.4, 0], [lerp(.6, .1, (t - 100) / 4), 2.7, 10.6, 0, 1.8, 0]);
  else if (t < 106) cam([-1.2, 1.4, lerp(5.7, 5.3, (t - 104) / 2), -1.75, 1.0, .7], [-.2, 1.7, 7.4, -.3, 1.5, 1]);
  else if (t < 108) cam([.2, 1.4, lerp(6.5, 6.2, (t - 106) / 2), 0, .88, 1.6], [0, 1.8, 7.4, 0, 1.4, 1.5]);
  else if (t < 110) cam([0, 1.7, 8.3, 0, 1.55, 0], [0, 2.1, 9.8, 0, 1.85, 0]);
  else if (t < 112) cam([sw, 1.8, 9.0, 0, 1.5, 0], [0, 2.2, 10.4, 0, 1.9, 0]);
  else if (t < 116) cam([sw, 1.7, lerp(8.8, 8.0, (t - 112) / 4), 0, 1.45, 0], [sw * .5, 2.1, lerp(10.4, 9.8, (t - 112) / 4), 0, 1.88, 0]);
  else if (t < 118) cam([-.35, 1.6, lerp(5.9, 5.6, (t - 116) / 2) + 1.7, 0, 1.6, 0], [0, 1.9, 9.3, 0, 1.85, 0]);
  else cam([0, 1.8, lerp(8.4, 10.2, ss(118, 124, t)), 0, lerp(1.5, 1.95, ss(118, 124, t)), 0], [0, 2.1, lerp(9.8, 10.6, ss(118, 122, t)), 0, 1.95, 0]);
}
start(world);
