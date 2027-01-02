// Birch Lane, where Tess lives. art/birch.py builds it; x runs the way the road runs, and her house is at the far end.
import * as THREE from 'three';
import { shaft, pool } from './light.js';
import { glb, tex, small, dress, sky, skies, hour, grass, fireflies, moths, lightSampler, setLevel, ground, SKYT } from './world.js';
import { readPlace } from './solid.js';
const cl = (x, a, b) => Math.min(b, Math.max(a, x)), inb = (x, y, a, b, c, d) => x > a && x < b && y > c && y < d;
const CARS = [[-94, -2.5], [-49, 2.5]];
export const BIRCH = { name: 'birch', rect: [-140, -34, 176, 68], lamp: () => true, lines: false, CARS, sash: .86,        // (sash: how far up her window goes)
  ground: (x, z) => { const y = -z, a = Math.abs(y); if (a < 3.62) return -.075; if (a < 3.82) return x > 11.4 && x < 14.8 && y > 0 ? 0 : .045; if (inb(x, y, 1.5, 10.5, 12.599, 15)) return .32; if (inb(x, y, 4.35, 5.85, 11.99, 12.6)) return y > 12.28 ? .245 : .14; if (inb(x, y, 4.57, 5.64, 7.02, 11.77)) return .025; if (a > 5.4 && a < 6.8) return .04; return a > 7.2 ? .035 * Math.sin(x * .31 + 1) * Math.sin(y * .43) * cl((a - 7.2) / 2, 0, 1) : 0; },
  indoors: (l, p) => l.z < -15.05 && l.y > 2.9 && p.z > -15 && Math.abs(p.x - 3.6) > 1.8,
  hard: (x, y) => Math.abs(y) < 3.8 || Math.abs(Math.abs(y) - 6.1) < .72 || inb(x, y, 1.5, 10.5, 12, 15),
  show: (p, W) => { W.lawn.visible = p.x > -42; W.grass.visible = p.x < 3 || p.z < -11 && p.x < 5; }, wet: p => p.y < 4 && Math.abs(p.z) < 9, };
const FILES = ['birch.glb', 'birch_near.webp', 'birch_far.webp', 'birch_row.webp', 'birch_ground.webp', 'birch_mask.webp', 'birch_lamps.json', 'bike.glb', 'bike3.glb', 'tess.glb', 'tess.face', ...['coat', 'coat_n', 'face', 'face_n', 'strand', 'skin', 'tee', 'tee_n'].map(n => `tex/t_${n}.webp`)];
// asks for everything ahead of time, one thing after another, so that the ride can start without a wait
export async function prefetch() { for (const f of FILES) { try { await (await fetch(small('assets/' + f))).arrayBuffer(); } catch { } } }
export async function buildBirch(world, q) {
  setLevel(BIRCH); const A = 'assets/', scene = new THREE.Group(); world.add(scene);
  const [G, near, far, row, gl, gm, gt, dt, at, ct, st, lamps] = await Promise.all([glb(A + 'birch.glb'), tex(A + 'birch_near.webp', true, false), tex(A + 'birch_far.webp', true, false), tex(A + 'birch_row.webp', true, false), tex(A + 'birch_ground.webp', true, false), tex(A + 'birch_mask.webp', false, false), tex(A + 'tex/grass.webp'), tex(A + 'tex/dirt.webp'), tex(A + 'tex/asphalt.webp'), tex(A + 'tex/concrete.webp'), skies('blue', 'night'), fetch(A + 'birch_lamps.json').then(r => r.json())]);
  for (const t of [near, far, row, gl]) t.channel = 1; SKYT.value = st.blue;
  const W = { node: {}, lamps, gl, level: BIRCH, group: scene, skies: st, spill: { p: [0, 0, -50], e: 0, c: [1, .86, .60], live: true } }, jobs = []; lamps.push(W.spill); scene.add(G.scene); G.scene.traverse(o => { if (o.name) W.node[o.name] = o; }); dress(G.scene, W, { near, far, row }, { gl, gm, gt, dt, at, ct }, jobs); await Promise.all(jobs);
  W.node.momlamp.visible = false; W.sampler = lightSampler(gl); const mask = lightSampler(gm, true); W.sky = sky(st.blue); W.sky.layers.enable(1); scene.add(W.sky);
  // grass where you can walk, and along the road where you only pass
  const plant = (much, near) => Object.assign(r => { let x, y; const e = near ? r() * .72 : 1; if (e < .62) { x = -5.4 + r() * 21.8; y = 7 + r() * 11.4; } else if (e < .72) { x = -5.4 + r() * 21.8; y = 3.85 + r() * 1.5; } else { x = -138 + r() * 172; y = (r() < .5 ? 1 : -1) * (r() < .55 ? 3.85 + r() * 1.5 : 6.95 + r() * r() * 5); }
    if (inb(x, y, 1.3, 10.7, 12.4, 25) || inb(x, y, 4.5, 5.7, 7, 12.6) || inb(x, y, 11.6, 14.6, 3.6, 19) || Math.abs(Math.abs(y) - 6.1) < .74) return null; const ed = Math.min(Math.abs(y) - 3.8, Math.abs(Math.abs(y) - 5.36), Math.abs(Math.abs(y) - 6.86)); if (!near && x > -5.4 && x < 16.4 && y > 0) return null; return [x, y, ed < .12 && ed > -.1 ? 1.5 : 1]; }, { much });
  W.lawn = grass(gl, gt, mask, q, 0, plant(.92, true)); W.grass = grass(gl, gt, mask, q, 0, plant(.55, false)); scene.add(W.grass, W.lawn);
  W.shafts = lamps.filter(l => l.e === 420).map(l => { const s = shaft(6.75, 2.7, '#ffb469'); s.position.set(l.p[0], l.p[2] + .12, -l.p[1]); s.material.uniforms.uK.value = .075; s.userData.x = l.p[0]; scene.add(s); const g = pool(l.p[0], -l.p[1], 6.8, 7.5, '#ffb060', BIRCH.ground); g.material.uniforms.uK.value = 2.6; scene.add(g); s.userData.pool = g; return s; });
  { const s = W.shafts.find(s => s.userData.x === -114); W.last = { x: -114, y: -2.58, h: 6.82, shaft: s, pool: s.userData.pool }; }
  W.flies = fireflies({ flies: Math.round(q.flies * 1.6) }, r => r() < .6 ? [-5 + r() * 20, .3 + r() * r() * 2, -(7.5 + r() * 9)] : [-120 + r() * 120, .4 + r() * 1.6, (r() < .5 ? -1 : 1) * (7.5 + r() * 6)]); W.moths = moths([[4.35, 2.15, -14.05], [9.2, 6.7, 2.45], [3.6, 4.5, -14.85]]); scene.add(W.flies, W.moths); world.fog = new THREE.FogExp2(new THREE.Color(.235, .262, .258), .0085); BIRCH.solid = W.solid = readPlace(W, [-6.2, 16.9, -3.6, 19.6], [[9.7, 8]], BIRCH.ground, 3.4); hour(W, world, 'blue'); return W;
}
// everything in a place, put away for good
// (people remember the last place they stood in: so its shapes are really let go. what was only put there for a while goes on living)
const NONE = new THREE.BufferGeometry(); export const ours = W => { W.ours = new Set(); W.group.traverse(o => { if (o.geometry) W.ours.add(o); }); return W; };
export function putAway(world, W) { const seen = new Set(); W.group.traverse(o => { o.geometry?.dispose(); if (W.ours?.has(o)) o.geometry = NONE; for (const m of [o.material].flat()) if (m) { for (const k of ['map', 'lightMap']) if (m[k]) seen.add(m[k]); for (const k in m.uniforms || {}) if (m.uniforms[k].value?.isTexture) seen.add(m.uniforms[k].value); m.dispose(); } }); seen.add(W.gl); for (const t of seen) t.dispose(); world.remove(W.group); }
// ---- the bikes
// whose it is: Josie's, which is the blue one; Tess's, who took off whatever comes off; Zach's, who painted his himself. tail: where the red light sits
const BIKES = { J: ['bike'], T: ['bike3', null, [0, .665, -.33]], Z: ['bike2', '#5d6b3a'] };
export async function makeBike(world, who = 'J') {
  const [file, tint, tail] = BIKES[who], g = await glb(`assets/${file}.glb`), n = {}, B = { root: new THREE.Group(), n, tail: tail || [0, .50, -.88] }; g.scene.traverse(o => { if (o.name) n[o.name] ??= o; if (o.isMesh) { if (tint) { const c = o.geometry.attributes.color, t = new THREE.Color(tint); for (let i = 0; i < c.count; i++) { const r = c.getX(i), g = c.getY(i), b = c.getZ(i); if (b > r * 2.2 && g > r * 1.8) { const l = b / .39; c.setXYZ(i, t.r * l, t.g * l, t.b * l); } } } o.material = new THREE.MeshLambertMaterial({ vertexColors: true, side: 2 }); o.castShadow = true; } });
  const wrap = (o, x, y, z) => { const p = new THREE.Group(); p.position.set(x, y, z); o.removeFromParent(); o.position.set(0, 0, 0); p.add(o); return p; };
  const front = wrap(n.fork, 0, .64, .355), wf = wrap(n.wheel.clone(true), 0, -.305, .165), wr = wrap(n.wheel, 0, .335, -.50), cr = wrap(n.crank, 0, .30, -.08), pl = wrap(n.pedal.clone(true), .125, .30, 0), pr = wrap(n.pedal, -.125, .30, 0); front.add(wf); B.front = front; B.root.add(n.frame, front, wr, cr, pl, pr); world.add(B.root); const ax = new THREE.Vector3(0, .979, -.204);
  B.pose = (roll, crank, steer) => { wf.rotation.x = wr.rotation.x = roll; cr.rotation.x = -crank; front.quaternion.setFromAxisAngle(ax, steer); for (const [p, a] of [[pl, crank], [pr, crank + Math.PI]]) p.position.set(p.position.x, .30 + .155 * Math.sin(a), -.08 + .155 * Math.cos(a)); };
  B.park = (x, y, yaw, lean) => { B.root.rotation.set(0, yaw, lean, 'YXZ'); B.root.position.set(x, ground(x, -y) + .015, -y); B.pose(.4, -.6, .28); };
  // thrown down: it lies on the end of its handlebar and on both tyres, and the chain is on top
  B.lie = (x, y, yaw, roll = .4) => { B.root.rotation.set(0, yaw, -1.245, 'YXZ'); B.root.position.set(x, ground(x, -y) + .03, -y); B.pose(roll, 1.45, .26); }; return B;
}
