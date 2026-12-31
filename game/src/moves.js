// How real people stand about, talk with their hands, shrug, shiver and laugh; and how much of it to use when.
import * as THREE from 'three';
const M = Math, rnd = (a, b) => a + M.random() * (b - a), ss = (a, b, x) => { x = M.min(1, M.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
let D = null; export async function loadMoves() { if (D) return D; const buf = await (await fetch('assets/moves.bin')).arrayBuffer(), n = new DataView(buf).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))); H.d = new Int16Array(buf.slice(4 + n)); H.z = H.b.length * 4 + 3; return D = H; }
export const BONES = ['hips', 'spine', 'chest', 'head', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR'];
export const lengthOf = n => D?.c[n] ? D.c[n][1] / D.fps : 0; export const has = n => !!D?.c[n];
const q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion();
export const frame = () => { const o = { h: new THREE.Vector3() }; for (const b of BONES) o[b] = new THREE.Quaternion(); return o; };
// o: a frame to fill; at time t of clip n
export function sample(n, t, o) { const [at, len, loop] = D.c[n], f = t * D.fps, w = D.z; let i = M.floor(f), k = f - i, j; if (loop) { i = ((i % len) + len) % len; j = (i + 1) % len; } else { i = M.max(0, M.min(len - 1, i)); j = M.min(len - 1, i + 1); } const a = at / 2 + i * w, b = at / 2 + j * w, d = D.d; for (let c = 0; c < BONES.length; c++) { const p = a + c * 4, q = b + c * 4; q0.set(d[p], d[p + 1], d[p + 2], d[p + 3]).normalize(); q1.set(d[q], d[q + 1], d[q + 2], d[q + 3]).normalize(); o[BONES[c]].copy(q0.slerp(q1, k)); } const e = BONES.length * 4; o.h.set(d[a + e] + (d[b + e] - d[a + e]) * k, d[a + e + 1] + (d[b + e + 1] - d[a + e + 1]) * k, d[a + e + 2] + (d[b + e + 2] - d[a + e + 2]) * k).multiplyScalar(1e-5); return o; }
const hv = new THREE.Vector3(), qa = new THREE.Quaternion(); export const gaitFrame = () => { const o = frame(); for (const s of ['L', 'R']) { o['a' + s] = new THREE.Vector3(); o['f' + s] = new THREE.Quaternion(); o['t' + s] = new THREE.Quaternion(); } return o; };
// ph: 0 when her left heel comes down. S: how long the step is meant to be
export function gait(n, ph, S, o) {
  const [at, N, S0] = D.w[n], w = (BONES.length + 7) * 4, f = ((ph % 1) + 1) % 1 * N, i = M.floor(f) % N, j = (i + 1) % N, k = f - M.floor(f), a = at / 2 + i * w, b = at / 2 + j * w, d = D.d, big = S / S0, lift = .55 + .45 * M.min(1.25, big); const qq = (c, t) => { const p = a + c * 4, q = b + c * 4; q0.set(d[p], d[p + 1], d[p + 2], d[p + 3]).normalize(); q1.set(d[q], d[q + 1], d[q + 2], d[q + 3]).normalize(); t.copy(q0.slerp(q1, k)); }, vv = (c, t) => { const p = a + c * 4, q = b + c * 4; return t.set(d[p] + (d[q] - d[p]) * k, d[p + 1] + (d[q + 1] - d[p + 1]) * k, d[p + 2] + (d[q + 2] - d[p + 2]) * k).multiplyScalar(1e-4); };
  for (let c = 0; c < BONES.length; c++) qq(c, o[BONES[c]]); const e = BONES.length; vv(e, o.h); o.h.z *= big; ['L', 'R'].forEach((s, m) => { const c = e + 1 + m * 3; vv(c, o['a' + s]); o['a' + s].z *= big; qq(c + 1, o['f' + s]); qq(c + 2, o['t' + s]); }); return o;
}
export function mixGait(a, b, k) { blend(a, b, k); for (const s of ['L', 'R']) { a['a' + s].lerp(b['a' + s], k); a['f' + s].slerp(b['f' + s], k); a['t' + s].slerp(b['t' + s], k); } return a; }
export const stepOf = n => D?.w[n]?.[2] || 1.3;
export function blend(a, b, k) { for (const n of BONES) a[n].slerp(b[n], k); a.h.lerp(b.h, k); return a; }
// one body's worth of it
export class Mover {
  constructor(idles) { this.idles = idles; this.i = idles[M.random() * idles.length | 0]; this.t = rnd(0, 6); this.j = null; this.k = 0; this.left = rnd(9, 20); this.a = frame(); this.b = frame(); this.g = null; this.gf = frame(); this.gw = 0; this.old = null; this.of = frame(); }
  idle(n) { if (n === this.want) return; this.want = n; this.left = 0; }
  // k: how much, sp: how fast, arms: 'L' | 'R' | 'LR'
  play(n, { k = 1, sp = 1, from = 0, to = null, arms = 'LR', hold = false } = {}) { if (!has(n)) return 0; if (this.g && this.gw > .05) this.old = { ...this.g, w: this.gw }; const L = lengthOf(n); this.g = { n, t: from, k, sp, end: to ?? L, arms, hold, loop: D.c[n][2], age: 0 }; return (this.g.end - from) / sp; }
  stop() { if (this.g) { this.g.hold = false; this.g.end = M.min(this.g.end, this.g.t + .01); this.g.loop = 0; } }
  step(dt) {
    if (!D) return null; this.t += dt; this.left -= dt; if (this.left < 0 && !this.j) { const L = this.want ? [this.want] : this.idles.filter(x => x !== this.i); const n = L[M.random() * L.length | 0]; if (n && n !== this.i) { this.j = n; this.jt = rnd(0, lengthOf(n) * .6); this.k = 0; } this.left = rnd(10, 22); }
    sample(this.i, this.t, this.a); if (this.j) { this.jt += dt; this.k += dt / 1.3; sample(this.j, this.jt, this.b); blend(this.a, this.b, ss(0, 1, this.k)); if (this.k >= 1) { this.i = this.j; this.t = this.jt; this.j = null; } }
    const g = this.g; if (g) { g.t += dt * g.sp; g.age += dt; const out = g.loop || g.hold ? 9 : (g.end - g.t) / g.sp; this.gw = g.k * ss(0, .30, g.age) * ss(0, .38, out); if (!(g.loop || g.hold) && g.t >= g.end) { this.g = null; this.gw = 0; } else sample(g.n, g.hold && !g.loop ? M.min(g.t, g.end) : g.t, this.gf); if (this.old) { this.old.w -= dt * 3.2; if (this.old.w <= 0) this.old = null; else { this.old.t += dt * this.old.sp; sample(this.old.n, this.old.t, this.of); } } } else this.old = null;
    return this;
  }
}
