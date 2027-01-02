// How people move: acted and cleaned up by animators (Microsoft Rocketbox, MIT). here it is read, and one movement is led into the next.
import * as THREE from 'three';
const M = Math, rnd = (a, b) => a + M.random() * (b - a), cl = (x, a = 0, b = 1) => M.min(b, M.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
let D = null, N = 0; export const IX = {}, NAMES = [];
async function unpack(u) {
  if (typeof DecompressionStream !== 'undefined') try { return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()); } catch { }
  // phones too old to know how: the long way round
  let p = 0, bb = 0, bn = 0, n = 0, o = new Uint8Array(u.length * 6); const bits = k => { while (bn < k) { bb |= u[p++] << bn; bn += 8; } const v = bb & ((1 << k) - 1); bb >>>= k; bn -= k; return v; }, put = x => { if (n === o.length) { const q = new Uint8Array(n * 2); q.set(o); o = q; } o[n++] = x; }, tree = L => { const c = new Uint16Array(16), of = new Uint16Array(16), s = new Uint16Array(L.length); for (const l of L) c[l]++; c[0] = 0; for (let i = 1; i < 16; i++) of[i] = of[i - 1] + c[i - 1]; L.forEach((l, i) => { if (l) s[of[l]++] = i; }); return () => { let code = 0, first = 0, ix = 0; for (let l = 1; l < 16; l++) { code |= bits(1); const k = c[l]; if (code - first < k) return s[ix + code - first]; ix += k; first = (first + k) << 1; code <<= 1; } }; };
  const LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0], DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577];
  for (let last = 0; !last;) { last = bits(1); const t = bits(2); if (!t) { bb = bn = 0; const l = u[p] | u[p + 1] << 8; p += 4; for (let i = 0; i < l; i++) put(u[p++]); continue; } let lt, dt; if (t === 1) { lt = tree(Array.from({ length: 288 }, (_, i) => i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8)); dt = tree(Array(30).fill(5)); } else { const a = bits(5) + 257, b = bits(5) + 1, c = bits(4) + 4, C = Array(19).fill(0); for (let i = 0; i < c; i++) C[[16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15][i]] = bits(3); const ct = tree(C), L = []; while (L.length < a + b) { const s = ct(); if (s < 16) L.push(s); else { const v = s === 16 ? L[L.length - 1] : 0; for (let r = s === 16 ? 3 + bits(2) : s === 17 ? 3 + bits(3) : 11 + bits(7); r--;) L.push(v); } } lt = tree(L.slice(0, a)); dt = tree(L.slice(a)); } for (let s; (s = lt()) !== 256;) if (s < 256) put(s); else { s -= 257; let l = LB[s] + bits(LE[s]); const d = dt(), k = DB[d] + bits(d < 2 ? 0 : (d >> 1) - 1); while (l--) put(o[n - k]); } } return o.subarray(0, n);
}
export async function loadMoves() {
  if (D) return D; const buf = new Uint8Array(await (await fetch('assets/moves.bin')).arrayBuffer()), n = new DataView(buf.buffer).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(buf.subarray(4, 4 + n))), u = await unpack(buf.subarray(4 + n)); H.z = H.b.length * 3 + 5; H.zf = H.f.length * 3; H.d = new Int16Array(H.nb); H.g = new Int8Array(H.nf); H.t = u.subarray(2 * H.nb + 2 * H.nf);
  const back = (o, at, r, z, lo, hi) => { for (let c = 0, k = at; c < z; c++) { let v = 0; for (let i = 0; i < r; i++, k++) { const e = u[lo + k] | u[hi + k] << 8; v += e & 1 ? -(e + 1) / 2 : e / 2; o[at + i * z + c] = v; } } }; for (const c of Object.values(H.c)) { back(H.d, c[0], c[1], H.z, 0, H.nb); back(H.g, c[4], c[5], H.zf, 2 * H.nb, 2 * H.nb + H.nf); } for (const c of Object.values(H.w)) { back(H.d, c[0], c[1], H.z, 0, H.nb); back(H.g, c[4], 1, H.zf, 2 * H.nb, 2 * H.nb + H.nf); } for (const c of Object.values(H.k || {})) { back(H.d, c[0], c[1], H.z, 0, H.nb); back(H.d, c[3], c[1], 3, 0, H.nb); if (c[4] != null) back(H.d, c[4], c[1], 6, 0, H.nb); } for (const c of Object.values(H.kg || {})) back(H.g, c[0], c[1], H.zf, 2 * H.nb, 2 * H.nb + H.nf);
  if (!NAMES.length) { NAMES.push(...H.b, ...H.f); NAMES.forEach((b, i) => IX[b] = i); N = NAMES.length; PART.push(...NAMES.map(b => b === 'hips' ? 0 : /^(thigh|shin|foot|toe)/.test(b) ? 4 : /L$/.test(b) ? 2 : /R$/.test(b) ? 3 : 1)); } return D = H;
}
const PART = [];      // 0 hips, 1 back and head, 2 left arm, 3 right arm, 4 legs
export const lengthOf = n => D?.c[n] ? (D.c[n][1] - 1) / D.c[n][3] : 0, has = n => !!D?.c[n], clips = () => Object.keys(D.c), info = n => D.c[n];
// one moment of somebody: how far every bone is turned from the one it hangs on; h: where the hips are, in lengths of a leg; on: which foot stands
export class Pose { constructor() { this.q = Array.from({ length: N }, () => new THREE.Quaternion()); this.h = new THREE.Vector3(); this.on = [1, 1]; } get(b) { return this.q[IX[b]]; } copy(o) { for (let i = 0; i < N; i++) this.q[i].copy(o.q[i]); this.h.copy(o.h); this.on[0] = o.on[0]; this.on[1] = o.on[1]; return this; } }
// between two moments that are kept somebody goes on in a curve, through the one before and the one after as well: in a straight line from one to the next every movement would have little corners in it. CW: how much of each of the four
const CW = new Float64Array(4), curve = k => { const k2 = k * k, k3 = k2 * k; CW[0] = k2 - (k + k3) / 2; CW[1] = 1 - 2.5 * k2 + 1.5 * k3; CW[2] = k / 2 + 2 * k2 - 1.5 * k3; CW[3] = (k3 - k2) / 2; }, A4 = new Int32Array(4);
function turn4(d, s, c, o) {
  let X = 0, Y = 0, Z = 0, W = 0, x1 = 0, y1 = 0, z1 = 0, w1 = 0; for (const j of ORDER) { const p = A4[j] + c, x = d[p] * s, y = d[p + 1] * s, z = d[p + 2] * s, w = M.sqrt(M.max(0, 1 - x * x - y * y - z * z)); let g = CW[j]; if (j === 1) { x1 = x; y1 = y; z1 = z; w1 = w; } else if (x * x1 + y * y1 + z * z1 + w * w1 < 0) g = -g; X += x * g; Y += y * g; Z += z * g; W += w * g; }
  const n = 1 / M.sqrt(X * X + Y * Y + Z * Z + W * W); o.set(X * n, Y * n, Z * n, W * n);
}
const ORDER = [1, 2, 0, 3], along = (d, c) => d[A4[0] + c] * CW[0] + d[A4[1] + c] * CW[1] + d[A4[2] + c] * CW[2] + d[A4[3] + c] * CW[3];
// which four, f: where between 0 and len - 1. round: 1, the last one is the first one again ; 2, after the last one comes the first
function four(f, len, round, at, z) { if (round === 2) { const i = M.floor(f) % len; for (let j = 0; j < 4; j++) A4[j] = at + (i + j - 1 + len) % len * z; curve(f - M.floor(f)); return f - M.floor(f); } const L = len - 1, i = M.max(0, M.min(M.floor(f), L - 1)), k = f - i; A4[0] = at + (i > 0 ? i - 1 : round ? L - 1 : 0) * z; A4[1] = at + i * z; A4[2] = at + M.min(i + 1, L) * z; A4[3] = at + (i + 2 <= L ? i + 2 : round ? 1 : L) * z; curve(k); return k; }
const S1 = 1 / 4095, S2 = 1 / 127; function read(at, f, len, round, o) { const d = D.d, n = D.b.length, e = n * 3, k = four(f, len, round, at, D.z); for (let c = 0; c < n; c++) turn4(d, S1, c * 3, o.q[c]); o.h.set(along(d, e), along(d, e + 1), along(d, e + 2)).multiplyScalar(2 * S1); const g = A4[k < .5 ? 1 : 2] + e; o.on[0] = d[g + 3] > 0 ? 1 : 0; o.on[1] = d[g + 4] > 0 ? 1 : 0; }
const fing = (at, f, len, round, o) => { const nb = D.b.length; four(f, len, round, at, D.zf); for (let c = 0; c < D.f.length; c++) turn4(D.g, S2, c * 3, o.q[nb + c]); };
// o: the pose to fill; at time t of clip n. the last moment of one that goes round is its first
// (one that is not there, because a browser still has yesterday's file: they just stand)
export function sample(n, t, o) { const [at, len, loop, fps, fa, fn, ff] = D.c[n] || D.c[(n[0] === 'f' ? 'f' : 'm') + '_calm'], L = len - 1, f = loop ? ((t * fps) % L + L) % L : cl(t * fps, 0, L); read(at, f, len, loop, o); fing(fa, M.min(fn - 1, f / ff), fn, false, o); return o; }
// a performance: recorded from somebody, and fitted beforehand to this body and to the place it happens in (art/moves/takes.py). n: which one, t: seconds into it
// fills the pose, and says where the hips are (metres, from where it is measured), how far fingers are bent, left and right, and how much of that counts
// a recording that fits anybody (sitting, squatting) can be one as well. H: how high this one's hips are when standing
const HERE = new Float32Array(7); export function perform(n, t, o, H = .95) { if (!D.k[n]) { const h = sample(n, t, o).h; HERE[0] = h.x * H; HERE[1] = H + h.y * H; HERE[2] = h.z * H; HERE[3] = HERE[4] = 0; HERE[5] = HERE[6] = -1; return HERE; } const d = D.d, [at, len, fps, go] = D.k[n], f = cl(t * fps, 0, len - 1); read(at, f, len, false, o); const e = D.b.length * 3; for (let c = 0; c < 4; c++) HERE[3 + c] = M.max(0, along(d, e + (c < 2 ? c : c + 1))) * S1 * (c < 2 ? 4 : 1); four(f, len, false, go, 3); for (let c = 0; c < 3; c++) HERE[c] = along(d, c) / 4096; const G = D.kg?.[n]; if (G) { fing(G[0], cl(t * fps, 0, G[1] - 1), G[1], false, o); HERE[5] = HERE[6] = -1; } return HERE; }
// and where the thing is that she has in her right hand, seen from that hand, and how it is turned. false: nothing there
export function inHand(n, t, p, q) { if (!D.k[n]) return false; const d = D.d, [, len, fps, , go] = D.k[n]; if (go == null) return false; four(cl(t * fps, 0, len - 1), len, false, go, 6); p.set(along(d, 0) / 4096, along(d, 1) / 4096, along(d, 2) / 4096); turn4(d, S1, 3, q); return true; }
// where somebody stands at that moment, and which way: [x, z, yaw], from where it is measured
let SP; const SV = new THREE.Vector3(); export function stands(n, t) { const h = perform(n, t, SP ||= new Pose()); SV.set(1, 0, 0).applyQuaternion(SP.q[0]); return [h[0], h[2], M.atan2(-SV.z, SV.x)]; }
export const lasts = n => D.k[n] ? (D.k[n][1] - 1) / D.k[n][2] : lengthOf(n), acts = () => Object.keys(D?.k || {});
// ph: 0 when her left heel comes down
// (everybody who was recorded had their own idea of where their middle is, and who runs was a hand's breadth further ahead of it than who walks. here it is the same for all of them: nobody lurches when she starts to run, or stops)
const MID = {}; export function gait(n, ph, o) { const [at, len, , , fa] = D.w[n], f = ((ph % 1) + 1) % 1 * len; if (MID[n] == null) { let z = 0; for (let i = 0; i < len; i++) { read(at, i, len, 2, o); z += o.h.z; } MID[n] = z / len; } read(at, f, len, 2, o); o.h.z -= MID[n]; fing(fa, 0, 1, false, o); return o; }
// how much of a beat a moment in a talking clip is, 0..1; how far up the hands are
export const beatOf = (n, t) => { const c = D.c[n]; return D.t[c[7] + cl(M.round(t * c[3]), 0, c[1] - 1)] / 255; }, upOf = (n, t) => { const c = D.c[n]; return D.t[c[7] + c[1] + cl(M.round(t * c[3]), 0, c[1] - 1)] / 255; };
export const stride = n => D.w[n][1] && D.w[n][2], pace = n => D.w[n][2] * D.w[n][3] / D.w[n][1], gaits = () => Object.keys(D.w);
// k: how much of b, for each part of the body
export function blend(a, b, k) { const v = typeof k === 'number'; for (let i = 0; i < N; i++) { const w = v ? k : k[PART[i]]; if (w > 0) a.q[i].slerp(b.q[i], w); } const w = v ? k : k[4]; if (w > 0) a.h.lerp(b.h, w); if (w > .5) { a.on[0] = b.on[0]; a.on[1] = b.on[1]; } return a; }
// ---- arms. turning joint by joint from one pose into another swings a bent arm out to the side on its way. people do not do that: a hand takes the short way, a little in front of them, slowly at first and slowly at the end, and the farther it has to go the longer it takes
const V3 = () => new THREE.Vector3(), chain = () => ({ a: new THREE.Quaternion(), b: new THREE.Quaternion(), c: new THREE.Quaternion(), s: V3(), e: V3(), w: V3() }), A1 = chain(), A2 = chain(), A3 = chain(), JO = {}, U = V3(), W = V3(), X = V3(), Y = V3(), TO = V3(), TQ = new THREE.Quaternion();
export const armsOf = R => Object.fromEntries(['L', 'R'].map(S => [S, [['clav', 'uarm'], ['uarm', 'farm'], ['farm', 'hand']].map(([a, b]) => V3().copy(R[b + S].p).sub(R[a + S].p))])), need = d => cl(.26 + .95 * d, .36, .95), jerk = x => { x = cl(x); return x * x * x * (10 + x * (6 * x - 15)); };
// where shoulder, elbow and wrist are, seen from the chest. o: how long everything is
function arm(q, S, o, r) { const I = JO[S] ||= ['clav', 'uarm', 'farm'].map(n => IX[n + S]), l = o[S]; r.s.copy(l[0]).applyQuaternion(r.a.copy(q[I[0]])); r.e.copy(l[1]).applyQuaternion(r.b.copy(r.a).multiply(q[I[1]])).add(r.s); r.w.copy(l[2]).applyQuaternion(r.c.copy(r.b).multiply(q[I[2]])).add(r.e); return r; }
// that wrist goes there; the elbow stays on the side where it is. r: the arm as it is now
function wristTo(q, S, o, r, to) {
  const I = JO[S], lu = o[S][1].length(), lf = o[S][2].length(), L0 = M.max(r.w.distanceTo(r.s), (lu + lf) * .95), room = M.max((lu + lf) * .99 - L0, .004), far = to.distanceTo(r.s), d = M.max(far > L0 ? L0 + room * (1 - M.exp((L0 - far) / room)) : far, M.abs(lu - lf) + .02), want = M.acos(cl((d * d - lu * lu - lf * lf) / (2 * lu * lf), -1, 1));
  for (let i = 0; i < 2; i++) { U.copy(r.e).sub(r.s).normalize(); W.copy(r.w).sub(r.e).normalize(); X.crossVectors(U, W); Y.set(-1, 0, 0).applyQuaternion(r.b); const now = M.atan2(X.length(), U.dot(W)); X.addScaledVector(Y, .05); X.addScaledVector(U, -X.dot(U)).normalize(); TQ.setFromAxisAngle(X, want - now); r.c.premultiply(TQ); r.w.sub(r.e).applyQuaternion(TQ).add(r.e); }
  U.copy(r.w).sub(r.s).normalize(); W.copy(to).sub(r.s).normalize(); TQ.setFromUnitVectors(U, W); r.b.premultiply(TQ); r.c.premultiply(TQ); q[I[1]].copy(r.a).conjugate().multiply(r.b); q[I[2]].copy(r.b).conjugate().multiply(r.c);
}
// an arm of a on its way to where b has it. k: how far it has come
function armTo(a, b, S, o, k) {
  if (k <= 0) return; const P = S === 'L' ? 2 : 3; if (k < 1) { arm(a.q, S, o, A1); arm(b.q, S, o, A2); } for (let i = 0; i < N; i++) if (PART[i] === P) a.q[i].slerp(b.q[i], k); if (k >= 1) return;
  arm(a.q, S, o, A3); TO.copy(A1.w).lerp(A2.w, k); TO.z += .4 * k * (1 - k) * M.min(1.2, A1.w.distanceTo(A2.w) / .4); TO.lerp(A3.w, 1 - cl(M.min(k, 1 - k) * 12)); wristTo(a.q, S, o, A3, TO);
}
// from one clip to the next without a jump: what is left of the old movement runs out by itself. (after Bollo, Gears of War)
const quint = (K, k, x0, v, T) => { v = cl(v, -9, 0); const t1 = v < -.01 ? M.min(T, -5 * x0 / v) : T, t2 = t1 * t1, a = M.max(0, (-8 * v * t1 - 20 * x0) / t2); K[k] = t1; K[k + 1] = -(a * t2 + 6 * v * t1 + 12 * x0) / (2 * t2 * t2 * t1); K[k + 2] = (3 * a * t2 + 16 * v * t1 + 30 * x0) / (2 * t2 * t2); K[k + 3] = -(3 * a * t2 + 12 * v * t1 + 20 * x0) / (2 * t2 * t1); K[k + 4] = a / 2; K[k + 5] = v; K[k + 6] = x0; }, left = (K, k, t) => t >= K[k] ? 0 : ((((K[k + 1] * t + K[k + 2]) * t + K[k + 3]) * t + K[k + 4]) * t + K[k + 5]) * t + K[k + 6];
export class Ease {
  // o: how long her arms are, so that hands go straight. just: only these parts of her
  constructor(o = null, just = null) { this.t = 9; this.T = 0; this.ax = Array.from({ length: N }, V3); this.k = new Float32Array(N * 7 + 21); this.h = V3(); this.q = new THREE.Quaternion(); this.far = false; this.o = o; this.just = just; this.w = { L: V3(), R: V3() }; this.at = { L: V3(), R: V3() }; }
  // far: the hips come from somewhere else, too, with the speed they had
  begin(now, was, was2, dt, T, far = false) {
    const q = this.q, K = this.k, o = this.o; if (o) for (const S of ['L', 'R']) { arm(now.q, S, o, A1); arm(was.q, S, o, A2); const d = this.w[S].copy(A2.w).sub(A1.w).length(); T = M.max(T, M.min(d * 9, 1) * need(d)); }
    this.t = 0; this.T = T; if (o) for (const [S, i] of [['L', N * 7 + 7], ['R', N * 7 + 14]]) { const w = this.w[S], d = w.length(); K[i] = 0; if (d < 1e-4) continue; w.divideScalar(d); arm(now.q, S, o, A1); arm(was2.q, S, o, A2); quint(K, i, d, (d - A2.w.sub(A1.w).dot(w)) / M.max(dt, .004), T); }
    for (let i = 0; i < N; i++) {
      if (this.just && !this.just.includes(PART[i])) { K[i * 7] = 0; continue; }
      q.copy(now.q[i]).conjugate().premultiply(was.q[i]); if (q.w < 0) q.set(-q.x, -q.y, -q.z, -q.w); const s = M.hypot(q.x, q.y, q.z), x0 = 2 * M.atan2(s, q.w), ax = this.ax[i]; if (s < 1e-5) { K[i * 7] = 0; continue; } ax.set(q.x / s, q.y / s, q.z / s);
      q.copy(now.q[i]).conjugate().premultiply(was2.q[i]); let x1 = 2 * M.atan2(q.x * ax.x + q.y * ax.y + q.z * ax.z, q.w); if (x1 > M.PI) x1 -= 2 * M.PI; if (x1 < -M.PI) x1 += 2 * M.PI; quint(K, i * 7, x0, (x0 - x1) / M.max(dt, .004), T);
    } this.h.copy(was.h).sub(now.h); this.far = far; if (far) { const d = this.h.length(); if (d > 1e-5) { this.h.divideScalar(d); quint(K, N * 7, d, (d - was2.h.clone().sub(now.h).dot(this.h)) / M.max(dt, .004), T); } else K[N * 7] = 0; }
  }
  run(p, dt) {
    this.t += dt; const t = this.t, o = this.o; if (t >= this.T) return; if (o) for (const S of ['L', 'R']) this.at[S].copy(arm(p.q, S, o, A1).w);
    for (let i = 0; i < N; i++) { const x = left(this.k, i * 7, t); if (x > 1e-5) p.q[i].premultiply(this.q.setFromAxisAngle(this.ax[i], x)); }
    if (o) for (const [S, i] of [['L', N * 7 + 7], ['R', N * 7 + 14]]) if (this.k[i] > t) wristTo(p.q, S, o, arm(p.q, S, o, A3), TO.copy(this.at[S]).addScaledVector(this.w[S], left(this.k, i, t)));
    if (this.just) return; if (this.far) { p.h.addScaledVector(this.h, left(this.k, N * 7, t)); return; } const u = 1 - t / this.T; p.h.addScaledVector(this.h, u * u * u * (u * (u * 6 - 15) + 10)); }
}
// one body's worth of it. sets: for each way of being, the clips that go with it
export class Mover {
  constructor(sets, o) { this.sets = sets; this.o = o; this.way = 'stand'; this.p = new Pose(); this.b = new Pose(); this.was = new Pose(); this.was2 = new Pose(); this.e = new Ease(o); this.ha = new Pose(); this.ha2 = new Pose(); this.he = new Ease(o, [2, 3]); this.g = null; this.gf = new Pose(); this.gw = 0; this.aw = { L: 0, R: 0 }; this.still(); this.pick(); this.t = rnd(0, lengthOf(this.i)); sample(this.i, this.t, this.p); this.was.copy(this.p); this.was2.copy(this.p); this.jump = 0; }
  // only: nothing but this, for as long as somebody says so
  // full: there is something in one of her hands. nobody folds their arms round a flashlight
  pick() { const of = x => x.map ? x[0] : x, free = L => this.full ? L.filter(x => !/_arms$/.test(of(x))) : L; let L = this.only ? [this.only] : free(this.sets[this.way] || this.sets.stand); if (!L.length) L = this.sets.stand; const O = L.filter(x => of(x) !== this.i), c = (O.length ? O : L)[M.random() * (O.length || L.length) | 0], [n, a, b] = Array.isArray(c) ? c : [c]; this.i = n; const T = lengthOf(n); this.a0 = a ?? 0; this.a1 = b ?? T; this.t = this.a0 + (b == null ? 0 : rnd(0, (b - a) * .3)); this.left = b == null ? T * (T < 12 ? 2 : 1) - .05 : rnd(.8, 1.4) * (b - a); }
  holds(x) { if (!x === !this.full) return; this.full = x; if (x && /_arms$/.test(this.i)) { this.pick(); this.jump = M.max(this.jump, .9); } }
  be(way) { if (way === this.way) return; this.way = way; this.pick(); this.jump = .75; }
  // just like him over there
  as(m) { if (this.i === m.i) return; this.i = m.i; this.a0 = m.a0; this.a1 = m.a1; this.t = M.max(m.a0, m.t - rnd(.3, 1)); this.left = m.left + rnd(.6, 1.6); this.jump = 1; }
  // in this bit of a recording, which hand does more of it?
  busier(n, a, b) { const o = this.o, d = { L: 0, R: 0 }, w = { L: null, R: null }; for (let i = 0; i <= 8; i++) { const q = sample(n, a + (b - a) * i / 8, this.b).q; for (const S of ['L', 'R']) { arm(q, S, o, A1); d[S] += .25 * M.max(0, A1.w.y - A1.s.y + .55); if (w[S]) { d[S] += w[S].distanceTo(A1.w); w[S].copy(A1.w); } else w[S] = A1.w.clone(); } } return d.L > d.R ? 'L' : 'R'; }
  // k: how much, arms: 'L' | 'R' | 'LR', body: how much of the rest of her goes with it
  play(n, { k = 1, sp = 1, from = 0, to = null, arms = 'LR', body = 1, hold = false } = {}) { if (!has(n)) return 0; const on = !!this.g; if (on) { this.swap = true; this.jump = M.max(this.jump, .5); } const L = lengthOf(n); this.g = { n, t: from, k, sp, end: to ?? L, arms, body, hold, age: on ? 9 : 0, go: {}, back: {}, far: { L: 0, R: 0 } }; return (this.g.end - from) / sp; }
  // enough said: hands go down, as long as that takes them
  stop(q = .5) { const g = this.g; if (g) { g.hold = false; g.end = M.min(g.end, g.t + M.max(q, .5, need(M.max(g.far.L, g.far.R))) * g.sp); } }
  // has she got a hand on her hip, or her arms folded, t seconds from now?
  placed(t) { const o = this.o, q = sample(this.i, this.t + t, this.b).q; return ['L', 'R'].some(S => { arm(q, S, o, A1); return A1.w.y - A1.s.y > -.86 * (o[S][1].length() + o[S][2].length()); }); }
  step(dt) {
    if (!D) return null; const p = this.p; if (this.next) { this.jump = M.max(this.jump, this.next); this.next = 0; } this.t += dt; this.left -= dt; if (this.left <= 0) { const o = this.i, whole = this.a1 >= lengthOf(o) - .1; this.pick(); this.jump = M.max(this.jump, whole && this.a0 === 0 ? .5 : 1.1); } else if (this.t > this.a1) { if (!this.a0 && this.a1 >= lengthOf(this.i) - .1) this.t -= this.a1; else { this.t = this.a0; this.jump = M.max(this.jump, .9); } }
    sample(this.i, this.t, p); const g = this.g; this.gw = 0; if (g) { g.t += dt * g.sp; g.age += dt; g.left = g.hold ? 9 : (g.end - g.t) / g.sp; if (g.left <= 0) this.g = null; else { sample(g.n, g.hold ? M.min(g.t, g.end) : g.t, this.gf); if (g.left < .7) g.out ??= M.max(.2, g.left); const a = jerk(g.age / .6) * (g.out ? jerk(g.left / g.out) : 1), b = a * g.body * (.35 + .65 * g.k); this.gw = g.k * a; blend(p, this.gf, [b, b, 0, 0, b]);
      // while her hands are busy talking nobody sees what they would be doing otherwise: afterwards they hang, and do not go straight back to her hip
      if (b > .995 && !g.seen && this.way !== 'sit' && g.arms === 'LR') { g.seen = true; if ([0, .5, 1].some(u => this.placed(g.hold ? 0 : g.left + u))) { this.pick(); this.next = .9; } } } }
    if (this.jump) { this.e.begin(p, this.was, this.was2, dt, this.jump); this.jump = 0; } this.e.run(p, dt); const w = this.was2; this.was2 = this.was; this.was = w.copy(p); return p;
  }
  still() { this.wL = this.wR = this.wLv = this.wRv = 0; }
  // her arms, when she sets off and when she stops. a: how she goes ; w: how much of her does that by now. a hand that comes off her hip for that needs longer than her legs, and comes the short way
  swing(p, a, dt, w, go) {
    for (const S of ['L', 'R']) { const k = 'w' + S, far = arm(p.q, S, this.o, A1).w.distanceTo(arm(a.q, S, this.o, A2).w), q = cl((far - .28) / .25), f = (go ? 15 : 12) * (1 - .6 * q), d = this[k] - (go ? 1 : 0), v = this[k + 'v'], j = v + f * d, e = M.exp(-f * dt); this[k] = cl((go ? 1 : 0) + (d + j * dt) * e); this[k + 'v'] = (v - f * j * dt) * e; armTo(p, a, S, this.o, this[k]); }
    // and while she walks nobody sees how she would be standing: her arms are to hang when she stops. a hand on her hip comes later, by itself
    if (w > .995 && !this.g && (this.rt = (this.rt || 0) - dt) < 0) { this.rt = .25; for (let i = 0; i < 6 && [0, .3, .7, 1.1, 1.6].some(u => this.placed(u)); i++) this.pick(); }
  }
  // and what her hands have to say, over whatever her arms are doing just now. p: all of her, standing or walking ; walk: how much of that is walking
  hands(p, dt, walk = 0) {
    const g = this.g, o = this.o; this.aw.L = this.aw.R = 0; if (g) for (const S of ['L', 'R']) if (g.arms.includes(S)) {
      const w = arm(p.q, S, o, A1).w, far = g.far[S] = w.distanceTo(arm(this.gf.q, S, o, A2).w); g.go[S] ??= need(w.distanceTo(arm(sample(g.n, g.hold ? g.end : g.t + .5, this.b).q, S, o, A2).w)); if (!g.back[S] && g.left <= need(far)) g.back[S] = M.max(.2, g.left);
      armTo(p, this.gf, S, o, this.aw[S] = g.k * jerk(g.age / g.go[S]) * (g.back[S] ? jerk(g.left / g.back[S]) : 1) * (1 - .12 * walk));
    }
    if (this.swap && this.h2) this.he.begin(p, this.ha, this.ha2, dt, .4); this.swap = false; this.he.run(p, dt); const w = this.ha2; this.ha2 = this.ha; this.ha = w.copy(p); this.h2 = true; return p;
  }
}
export const makePose = () => new Pose();
