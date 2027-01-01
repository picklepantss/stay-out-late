// Something hard to do with a whole body: climbing, sitting down on an edge, falling, landing.
// Hands and feet are put on real things and stay there; hips and back are drawn through the air between them; elbows and knees follow.
// Everything is written down in the plan of the place: x, y on the ground, h up. y goes away from the street, she faces the street (-y).
import * as THREE from 'three';
const M = Math, cl = (x, a = 0, b = 1) => M.min(b, M.max(a, x)), ss = x => { x = cl(x); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, E = (x, y, z, o = 'YXZ') => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, o)), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const FLAT = s => new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), s * 1.45).multiply(new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), -1.42));
// a smooth line through [t, ...values], that never swings past a value it is meant to stop at
function line(K) {
  const n = K.length, w = K[0].length - 1, T = K.map(k => k[0]), m = K.map(() => new Array(w).fill(0)), d = [];
  for (let i = 0; i < n - 1; i++) d.push(K[i + 1].slice(1).map((v, c) => (v - K[i][c + 1]) / (T[i + 1] - T[i])));
  for (let i = 1; i < n - 1; i++) for (let c = 0; c < w; c++) { const a = d[i - 1][c], b = d[i][c]; if (a * b > 0) { const h0 = T[i] - T[i - 1], h1 = T[i + 1] - T[i], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0; m[i][c] = (w1 + w2) / (w1 / a + w2 / b); } }
  return t => { if (t <= T[0]) return K[0].slice(1); if (t >= T[n - 1]) return K[n - 1].slice(1); let i = 0; while (t > T[i + 1]) i++; const h = T[i + 1] - T[i], u = (t - T[i]) / h, u2 = u * u, u3 = u2 * u; return m[i].map((a, c) => (2 * u3 - 3 * u2 + 1) * K[i][c + 1] + (u3 - 2 * u2 + u) * h * a + (3 * u2 - 2 * u3) * K[i + 1][c + 1] + (u3 - u2) * h * m[i + 1][c]); };
}
// through all the places a hand or a foot is told to be, without stopping at each of them, and without swinging past one where it rests
function flow(K, t, at) {
  let i = 0; const n = K.length; while (i < n - 1 && t > K[i + 1].t) i++; const j = M.min(i + 1, n - 1), a = K[i], b = K[j], A = at(a), B = at(b); if (i === j || t <= a.t) return { a, b: a, u: 0, e: 0, c: A };
  const h = b.t - a.t, u = cl((t - a.t) / h), O = i > 0 && at(K[i - 1]), N = j < n - 1 && at(K[j + 1]), h0 = i > 0 ? a.t - K[i - 1].t : 1, h1 = j < n - 1 ? K[j + 1].t - b.t : 1, sl = (x, y, p, q) => { if (x * y <= 0) return 0; const w1 = 2 * q + p, w2 = q + 2 * p; return (w1 + w2) / (w1 / x + w2 / y); }, u2 = u * u, u3 = u2 * u;
  const c = A.map((v, k) => { const d = (B[k] - v) / h, m0 = O ? sl((v - O[k]) / h0, d, h0, h) : 0, m1 = N ? sl(d, (N[k] - B[k]) / h1, h, h1) : 0; return (2 * u3 - 3 * u2 + 1) * v + (u3 - 2 * u2 + u) * h * m0 + (3 * u2 - 2 * u3) * B[k] + (u3 - u2) * h * m1; });
  return { a, b, u, e: ss(u), c };
}
const bump = u => { u = M.pow(u, .85); return 16 * u * u * (1 - u) * (1 - u); };
// feet: { t, b: [x, y, h] under the ball of the foot, p: nose down, w: toes out, up: how high it is carried on the way here, rel: counted from her hips, o: [out, up, ahead], where the knee goes }
const BALL = V(0, -.097, .131), PALM = .047;      // the sole under her ankle; how much of a hand there is under a wrist, when it lies flat
function foot(K, s) {
  return (t, hip) => { const { a, b, u, e, c } = flow(K, t, k => [...(k.rel ? [k.b[0] + hip[0], k.b[1] + hip[1], k.b[2] + hip[2]] : k.b), k.p || 0, k.w ?? .1, k.toe || 0]), q = E(c[3], s * c[4], 0); c[2] += (b.up || 0) * bump(u); const oa = a.o || [0, 0, 0], ob = b.o || [0, 0, 0], ow = mix(a.o ? 1 : 0, b.o ? 1 : 0, e); return { p: V(c[0], c[2], -c[1]).sub(BALL.clone().applyQuaternion(q)), q, toe: c[5], ow, o: V(s * mix(oa[0], ob[0], e), mix(oa[1], ob[1], e), mix(oa[2], ob[2], e)) }; };
}
// hands: { t, p: [x, y, h] of the wrist, k: how it lies there, w: how much of it (0: the arm hangs as it likes), up, rel, el: which way the elbow points }
// 'knee': where her knees are, is known only once her legs are there
const HAND = { knee: null, flat: s => FLAT(s), down: s => E(.19, 0, 0).multiply(FLAT(s)), back: s => E(-.19, s * 2.3, 0).multiply(FLAT(s)), jamb: s => E(-.2, 0, s * 3.0), sash: s => E(-2.6, s * .2, 0), free: null };
function hand(K, s) {
  const lies = k => /^(flat|down|back)$/.test(k.k), holds = k => k.k && k.k !== 'knee' ? 1 : 0;
  return (t, hip) => {
    const at = k => k.k === 'knee' ? [0, 0, 0] : k.rel ? [k.p[0] + hip[0], k.p[1] + hip[1], k.p[2] + hip[2]] : lies(k) ? [k.p[0], k.p[1], k.p[2] + PALM] : k.p.slice(); let L = K, i = 0; while (i < K.length - 1 && t > K[i + 1].t) i++; const pair = K.slice(i, i + 2); if (K.slice(M.max(0, i - 1), i + 3).some(k => k.k === 'knee')) L = pair;
    const { a, b, u, e, c } = flow(L, t, at), ka = a.k === 'knee' ? 1 : 0, kb = b.k === 'knee' ? 1 : 0, kn = mix(ka, kb, e); if (ka || kb) { const A = at(a), B = at(b); for (let j = 0; j < 3; j++) c[j] = A[j] * (1 - e) * (1 - ka) + B[j] * e * (1 - kb); } c[2] += (b.up || 0) * bump(u);
    const qa = HAND[a.k || 'free'], qb = HAND[b.k || 'free'], el = k => k.el || [s * .75, -.45, -.55], x = el(a), y = el(b); return { p: V(c[0], c[2], -c[1]), kn, ka, kb, on: mix(holds(a), holds(b), e) * mix(a.w ?? 1, b.w ?? 1, e), qa: qa?.(s), qb: qb?.(s), e, w: mix(a.w ?? 1, b.w ?? 1, e), pole: V(...[0, 1, 2].map(j => mix(x[j], y[j], e))), grip: mix(a.g ?? (qa ? .18 : .7), b.g ?? (qb ? .18 : .7), e) }; };
}
export function stunt(d) {
  const hip = line(d.hip), hr = line(d.hr), sp = line(d.sp), ch = line(d.ch), kn = line((d.kn || [[0, .16]]).map(k => k.length < 3 ? [...k, .15] : k)), hd = line(d.hd || [[0, 0, 0, 0]]), F = { L: foot(d.L, 1), R: foot(d.R, -1) }, H = { L: hand(d.hL, 1), R: hand(d.hR, -1) }, len = d.hip[d.hip.length - 1][0];
  return { len, d, at(t, ox = 0) { const h = hip(t), [k, ku] = kn(t), o = { k: 1, h, hip: V(h[0] + ox, h[2], -h[1]), hr: E(...hr(t)), sp: E(...sp(t)), ch: E(...ch(t)), hd: hd(t) }; for (const [n, s] of [['L', 1], ['R', -1]]) { const f = o[n] = F[n](t, h), g = o['h' + n] = H[n](t, h); f.p.x += ox; g.p.x += ox * (1 - g.kn); f.pole = V(s * k, ku, ku > .5 ? 1.6 - ku : 1).multiplyScalar(1 - f.ow).add(f.o); } return o; } };
}
// puts one moment of it on somebody who faces the street. k: how much, on the way into it
export function wear(T, st, t, ox = 0, k = 1) { const o = st.at(t, ox), R = T.root, to = V(o.hip.x, o.hip.y - .870, o.hip.z); R.rotation.set(0, 0, 0); if (k < 1) { T.from ||= R.position.clone(); R.position.lerpVectors(T.from, to, k); } else { T.from = null; R.position.copy(to); } o.k = k; for (const v of [o.hip, o.L.p, o.R.p]) v.sub(R.position); for (const g of [o.hL, o.hR]) g.p.addScaledVector(R.position, g.kn - 1); T.st.stunt = o; return o; }
// the same for somebody who stays where they are: written down from between their feet, ahead is -y
export function act(st, t, k = 1) { const o = st.at(t); o.k = k; return o; }
