// Birch Lane, where Tess lives. art/birch.py builds it; x runs the way the road runs, and her house is at the far end.
import * as THREE from 'three';
import { glb, tex, dress, sky, grass, fireflies, moths, lightSampler, setLevel, ground, SKYT } from './world.js';
import { keepOut } from './player.js';
const cl = (x, a, b) => Math.min(b, Math.max(a, x)), inb = (x, y, a, b, c, d) => x > a && x < b && y > c && y < d;
const BOX = [[1.4, 10.6, 15, 24], [1.5, 4.12, 12.66, 12.86], [6.08, 10.5, 12.66, 12.86], [1.5, 1.7, 12.7, 15], [10.3, 10.5, 12.7, 15], [7.6, 9.6, 14.1, 15], [8.7, 10.1, 11.75, 12.4], [7.0, 8.4, 11.75, 12.4], [1.5, 2.5, 11.75, 12.4], [12.35, 14.25, 10.75, 16.1], [-9, -5.45, 7.6, 24], [10.9, 11.5, 15.2, 16.5], [16.5, 18, 9, 20]], CIR = [[-1.6, 10.4, .52], [.95, 9.45, .32], [1.6, 7.75, .55], [10.6, 4.55, .16], [13.0, 6.0, .42]];
// somebody else to walk around
export const keep = c => CIR.push(c);
const CARS = [[-94, -2.5], [-49, 2.5]];
export const BIRCH = { name: 'birch', rect: [-140, -34, 176, 68], lamp: () => true, lines: false, CARS,
  ground: (x, z) => { const y = -z, a = Math.abs(y); if (a < 3.62) return -.075; if (a < 3.82) return x > 11.4 && x < 14.8 && y > 0 ? 0 : .045; if (inb(x, y, 1.5, 10.5, 12.599, 15)) return .32; if (inb(x, y, 4.35, 5.85, 11.99, 12.6)) return y > 12.3 ? .245 : .14; if (inb(x, y, 4.57, 5.64, 7.02, 11.77)) return .025; if (a > 5.4 && a < 6.8) return .04; return a > 7.2 ? .035 * Math.sin(x * .31 + 1) * Math.sin(y * .43) * cl((a - 7.2) / 2, 0, 1) : 0; },
  indoors: (l, p) => l.z < -15.05 && l.y > 2.9 && p.z > -15 && Math.abs(p.x - 3.6) > 1.8,
  hard: (x, y) => Math.abs(y) < 3.8 || Math.abs(Math.abs(y) - 6.1) < .72 || inb(x, y, 1.5, 10.5, 12, 15),
  show: (p, W) => { W.lawn.visible = p.x > -42; W.grass.visible = p.x < 3 || p.z < -11 && p.x < 5; }, wet: p => p.y < 4 && Math.abs(p.z) < 9,
  solve: p => { for (let i = 0; i < 3; i++) { p.x = cl(p.x, -3.9, 16.2); p.y = cl(p.y, -3.3, 18.2); keepOut(p, BOX, CIR); } return p; },
  blocked: (x, y, h) => h < 7 && inb(x, y, 1.3, 10.7, 14.9, 24) || h > 2.35 && h < 3.35 && inb(x, y, 1.3, 10.7, 12.2, 15) || h < 1.6 && inb(x, y, 12.3, 14.3, 10.7, 16.2) || h < 1.8 && (inb(x, y, -9, -5.4, 7.6, 24) || inb(x, y, 16.4, 18, 9, 20) || y > 18.4) || h < 4.5 && Math.hypot(x + 1.6, y - 10.4) < .45 };
const FILES = ['birch.glb', 'birch_near.webp', 'birch_far.webp', 'birch_row.webp', 'birch_ground.webp', 'birch_mask.webp', 'birch_lamps.json', 'bike.glb', 'tess.glb', 'tess.face', ...['coat', 'coat_n', 'face', 'face_n', 'strand', 'skin', 'tee', 'tee_n'].map(n => `tex/t_${n}.webp`)];
// asks for everything ahead of time, one thing after another, so that the ride can start without a wait
export async function prefetch() { for (const f of FILES) { try { await (await fetch('assets/' + f)).arrayBuffer(); } catch { } } }
export async function buildBirch(world, q) {
  setLevel(BIRCH); const A = 'assets/', scene = new THREE.Group(); world.add(scene);
  const [G, near, far, row, gl, gm, gt, dt, at, ct, st, lamps] = await Promise.all([glb(A + 'birch.glb'), tex(A + 'birch_near.webp', true, false), tex(A + 'birch_far.webp', true, false), tex(A + 'birch_row.webp', true, false), tex(A + 'birch_ground.webp', true, false), tex(A + 'birch_mask.webp', false, false), tex(A + 'tex/grass.webp'), tex(A + 'tex/dirt.webp'), tex(A + 'tex/asphalt.webp'), tex(A + 'tex/concrete.webp'), tex(A + 'sky.webp', true, false), fetch(A + 'birch_lamps.json').then(r => r.json())]);
  for (const t of [near, far, row, gl]) t.channel = 1; st.wrapS = THREE.RepeatWrapping; SKYT.value = st;
  const W = { node: {}, lamps, gl, level: BIRCH, group: scene }, jobs = []; scene.add(G.scene); G.scene.traverse(o => { if (o.name) W.node[o.name] = o; }); dress(G.scene, W, { near, far, row }, { gl, gm, gt, dt, at, ct }, jobs); await Promise.all(jobs);
  W.node.momlamp.visible = false; W.sampler = lightSampler(gl); const mask = lightSampler(gm, true); W.sky = sky(st); W.sky.layers.enable(1); scene.add(W.sky);
  // grass where you can walk, and along the road where you only pass
  const plant = (much, near) => Object.assign(r => { let x, y; const e = near ? r() * .72 : 1; if (e < .62) { x = -5.4 + r() * 21.8; y = 7 + r() * 11.4; } else if (e < .72) { x = -5.4 + r() * 21.8; y = 3.85 + r() * 1.5; } else { x = -138 + r() * 172; y = (r() < .5 ? 1 : -1) * (r() < .55 ? 3.85 + r() * 1.5 : 6.95 + r() * r() * 5); }
    if (inb(x, y, 1.3, 10.7, 12.4, 25) || inb(x, y, 4.5, 5.7, 7, 12.6) || inb(x, y, 11.6, 14.6, 3.6, 19) || Math.abs(Math.abs(y) - 6.1) < .74) return null; const ed = Math.min(Math.abs(y) - 3.8, Math.abs(Math.abs(y) - 5.36), Math.abs(Math.abs(y) - 6.86)); if (!near && x > -5.4 && x < 16.4 && y > 0) return null; return [x, y, ed < .12 && ed > -.1 ? 1.5 : 1]; }, { much });
  W.lawn = grass(gl, gt, mask, q, 0, plant(.92, true)); W.grass = grass(gl, gt, mask, q, 0, plant(.55, false)); scene.add(W.grass, W.lawn);
  W.flies = fireflies({ flies: Math.round(q.flies * 1.6) }, r => r() < .6 ? [-5 + r() * 20, .3 + r() * r() * 2, -(7.5 + r() * 9)] : [-120 + r() * 120, .4 + r() * 1.6, (r() < .5 ? -1 : 1) * (7.5 + r() * 6)]); W.moths = moths([[4.35, 2.15, -14.05], [9.2, 6.7, 2.45], [3.6, 4.5, -14.85]]); scene.add(W.flies, W.moths); world.fog = new THREE.FogExp2(new THREE.Color(.235, .262, .258), .0085); return W;
}
// everything in a place, put away for good
export function putAway(world, W) { const seen = new Set(); W.group.traverse(o => { o.geometry?.dispose(); for (const m of [o.material].flat()) if (m) { for (const k of ['map', 'lightMap']) if (m[k] && k === 'lightMap') seen.add(m[k]); m.dispose(); } }); seen.add(W.gl); for (const t of seen) t.dispose(); world.remove(W.group); }
// ---- the bike
// tint: whose it is. nothing for Josie's, which is the blue one
export async function makeBike(world, tint = null, basket = true) {
  const g = await glb(basket ? 'assets/bike.glb' : 'assets/bike2.glb'), n = {}, B = { root: new THREE.Group(), n }; g.scene.traverse(o => { if (o.name) n[o.name] ??= o; if (o.isMesh) { if (tint) { const c = o.geometry.attributes.color, t = new THREE.Color(tint); for (let i = 0; i < c.count; i++) { const r = c.getX(i), g = c.getY(i), b = c.getZ(i); if (b > r * 2.2 && g > r * 1.8) { const l = b / .39; c.setXYZ(i, t.r * l, t.g * l, t.b * l); } } } o.material = new THREE.MeshLambertMaterial({ vertexColors: true, side: 2 }); o.castShadow = true; } });
  const wrap = (o, x, y, z) => { const p = new THREE.Group(); p.position.set(x, y, z); o.removeFromParent(); o.position.set(0, 0, 0); p.add(o); return p; };
  const front = wrap(n.fork, 0, .64, .355), wf = wrap(n.wheel.clone(true), 0, -.305, .165), wr = wrap(n.wheel, 0, .335, -.50), cr = wrap(n.crank, 0, .30, -.08), pl = wrap(n.pedal.clone(true), .125, .30, 0), pr = wrap(n.pedal, -.125, .30, 0); front.add(wf); B.root.add(n.frame, front, wr, cr, pl, pr); world.add(B.root); const ax = new THREE.Vector3(0, .979, -.204);
  B.pose = (roll, crank, steer) => { wf.rotation.x = wr.rotation.x = roll; cr.rotation.x = -crank; front.quaternion.setFromAxisAngle(ax, steer); for (const [p, a] of [[pl, crank], [pr, crank + Math.PI]]) p.position.set(p.position.x, .30 + .155 * Math.sin(a), -.08 + .155 * Math.cos(a)); };
  B.park = (x, y, yaw, lean) => { B.root.rotation.set(0, yaw, lean, 'YXZ'); B.root.position.set(x, ground(x, -y) + .015, -y); B.pose(.4, -.6, .28); }; return B;
}
