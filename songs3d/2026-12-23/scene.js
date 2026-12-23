// Wobble Wobble, Who's Inside? Five coloured eggs hatch into five baby friends.
import { WIDE, B, clamp, lerp, ss, meadow, gh, nest, makeEgg, playEgg, hatch, hopTo, chick, turtle, penguin, dino, owl, confetti, sung, pose, setCam, start } from '../engine/kit.js';
meadow('day'); nest(); const conf = confetti(140);
const pets = [chick(), turtle(), penguin(), dino(), owl()];
const eggs = [['#ffdf14', '#ffffff'], ['#3fc65a', '#d9ffd0'], ['#2f8df5', '#d6efff'], ['#ff5f9e', '#ffe0ee']].map(p => makeEgg(...p)); eggs.push(makeEgg('#fffdf5', '', ['#ff5f6d', '#ffb020', '#3fc65a', '#2f8df5', '#a86bff', '#ff7fc0']));
const on = (x, z, y = 0) => [x, gh(x, z) + y, z];
const home = WIDE ? [on(-2.15, -.7), on(2.15, -.7), on(-3.5, -1.5), on(3.5, -1.5)] : [on(-.98, -1.75), on(.98, -1.75), on(-.9, -3), on(.9, -3)];
const line = WIDE ? [-3.1, -1.55, 1.55, 3.1, 0].map(x => on(x, 1.35 - Math.abs(x) * .12)) : [on(-.7, .9), on(.7, .9), on(-1.1, -1.2), on(1.1, -1.2), on(0, -1.6)];
const FRONT = on(0, 1.75), HATCH = [0, .56, 0], start0 = [2, 10, 18, 26, 36]; // bar each egg drops in
// what each baby does in its own verse (b = beats since the verse began)
const act = [
  (u, b) => { u.arms.forEach(a => a.p.rotation.z = a.side * (1.3 + .95 * Math.sin(b * Math.PI * 2))); u.root.position.y += .28 * Math.abs(Math.sin(b * Math.PI)); },
  (u, b) => { u.head.position.y = .98 + .2 * Math.max(0, Math.sin(b * Math.PI / 2)); u.root.position.x = .8 * Math.sin(b * Math.PI / 8); u.root.rotation.y = .5 * Math.cos(b * Math.PI / 8); },
  (u, b) => { u.root.position.x = (b > 4 && b < 12 ? 1.15 : .5) * Math.sin(b * Math.PI / 4); u.root.rotation.z = .2 * Math.sin(b * Math.PI); u.arms.forEach(a => a.p.rotation.z = a.side * (.95 + .35 * Math.sin(b * Math.PI))); },
  (u, b) => { u.root.position.y += .34 * Math.max(0, Math.sin((b % 1) * Math.PI)); u.root.rotation.y = b >= 12 ? .9 * Math.sin(b * Math.PI / 2) : 0; u.root.rotation.z = .09 * Math.sin(b * Math.PI); },
  (u, b) => { u.root.position.y += .5 + .22 * Math.sin(b * Math.PI); u.arms.forEach(a => a.p.rotation.z = a.side * (1.5 + .9 * Math.sin(b * Math.PI * 2))); u.head.rotation.y = b > 4 && b < 8 ? .7 * Math.sin(b * Math.PI / 2) : 0; },
];
function world(t) {
  const bar = t / 2, m = sung(t), sway = Math.sin(t * .8) * .14; conf.at(-1); eggs.forEach(e => e.visible = false); pets.forEach(u => { u.root.visible = false; u.root.rotation.set(0, 0, 0); u.root.scale.setScalar(1); u.head.rotation.y = 0; });
  let v = -1; start0.forEach((s, i) => { if (bar >= s) v = i; }); const party = bar >= 34 && bar < 36, end = bar >= 44, lt = v < 0 ? -1 : t - start0[v] * 2, b = lt / B;
  if (end) { const s = t - 88, b = s / B; pets.forEach((u, i) => { const from = i === 4 ? FRONT : home[i]; if (s < .6) { hopTo(u, from, line[i], ss(0, .55, s)); pose(u, t, i, .3, 1); return; }
      const who = b < 20 ? Math.floor(b / 4) : -1, solo = who === i; u.root.visible = true; u.root.position.set(...line[i]); u.root.rotation.y = -line[i][0] * .07 + (b >= 28 && b < 32 ? ss(28, 31, b) * 6.2832 : 0); if (solo) u.root.position.z += .5 * Math.sin(clamp((b % 4) / 4) * Math.PI); pose(u, t, i % 2, who < 0 || solo ? m : .15, solo ? 1.8 : who < 0 ? 1.15 : .7);
      if (b >= 32) u.arms.forEach(a => { if (a.side > 0) a.p.rotation.z = 2.5 + .45 * Math.sin(t * 9 + i); }); });
    if (b >= 24 && b < 28) conf.at(s - 13, 0, 1.6, 1);
    WIDE ? setCam(sway * 2, 1.9, lerp(9.0, 8.3, ss(0, 32, b)) + .5 * ss(44, 56, b), 0, 1.0, 0) : setCam(sway, 2.2, 9.2, 0, 1.3, 0); return; }
  pets.forEach((u, i) => { const s0 = start0[i] * 2, st = t - s0; // life of each baby: hatch -> jump out in front -> own verse -> jump home
    const leave = 16; if (st < 5) return; if (st < 8) { hatch(u, st - 5); pose(u, t, 0, st < 6 ? 1 - ss(1, 1.3, st - 5) * .7 : m, 1.05); }
    else if (st < leave) { const k = ss(8, 8.5, st); hopTo(u, HATCH, FRONT, k); pose(u, t, 0, m, .9); if (k >= 1) act[i](u, (st - 8) / B); }
    else if (i < 4) { const k = ss(leave, leave + .55, st), p = party ? .35 * Math.abs(Math.sin((t / B + i) * Math.PI)) : 0; hopTo(u, FRONT, home[i], k); if (k >= 1) { u.root.rotation.y = -home[i][0] * .12; u.root.position.y += p; if (bar >= 34 && bar < 35 && Math.floor((t - 68) / B) === i) u.root.position.y += .5 * Math.sin(((t / B) % 1) * Math.PI); } pose(u, t, i, party || b < 8 ? m : .2, party ? 1.3 : .75); } });
  if (v >= 0 && !party && lt < 16) { playEgg(eggs[v], lt, v === 4 ? 1.1 : 1); if (v === 4 && lt >= 8) eggs[4].visible = true; } // shell stays while the baby performs
  if (lt >= 5) conf.at(lt - 5);
  // camera
  if (v < 0) setCam(lerp(-2.6, 0, ss(0, 2, bar)), 2.1, lerp(8.5, 6.6, ss(0, 2, bar)), 0, 1.2, 0);
  else if (party) setCam(sway * 2, 2.0, lerp(8.2, 7.4, (bar - 34) / 2), 0, 1.0, -.4);
  else if (b < 4) setCam(sway + .2, 1.95, lerp(6.6, 6.1, b / 4), 0, 1.3, 0);
  else if (b < 8) setCam(lerp(-1.1, -.6, (b - 4) / 4), 1.55, lerp(5.3, 4.9, (b - 4) / 4), 0, 1.25, 0);
  else if (b < 10) { const n = Math.exp(-(b % 1) * 5) * .035; setCam(n * Math.sin(t * 80), 1.6 + n * Math.cos(t * 70), b < 9 ? 4.6 : 4.1, 0, 1.2, 0); }
  else if (b < 12) setCam(0, 1.75, lerp(5.9, 5.5, ss(10, 12, b)), 0, 1.6, 0);
  else if (b < 16) setCam(lerp(.35, .1, (b - 12) / 4), 1.7, lerp(4.75, 4.45, (b - 12) / 4), 0, 1.5, 0);
  else { const n = v === 3 ? Math.exp(-(b % 1) * 6) * .04 : 0, c = Math.floor((b - 16) / 8); c ? setCam(lerp(1.3, .7, (b - 24) / 8), 1.35 + n, 6.3, 0, v === 4 ? 1.2 : .95, 1.2) : setCam(lerp(-.7, 0, (b - 16) / 8), 1.7 + n, 7.0, 0, v === 4 ? 1.25 : 1.0, 1); }
}
start(world);
