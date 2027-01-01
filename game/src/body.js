// A body that moves. underneath, what the recorded people do; over it whatever this moment needs: feet that stay where they were put, hands on things, a saddle, a ledge, somebody to look at.
// Everything is worked out in her own space (x her left, y up, z forward).
import * as THREE from 'three';
import { Mover, Ease, NAMES, gait, blend, makePose, stride, pace, perform, armsOf } from './moves.js';
import { SETS, GAITS, FIT, speak } from './manner.js'; import { level, steps } from './world.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), E = (x, y, z, o = 'YXZ') => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, o));
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), sn = (t, s) => Math.sin(t + s) * .6 + Math.sin(t * 1.73 + s * 2.1) * .4, UPY = V(0, 1, 0), I_ = Q();
export const FING = ['thumb', 'index', 'middle', 'ring', 'pinky'], SIDES = [['L', 1], ['R', -1]];
// a hand laid flat on something, fingers forward; her left hand on a strap; where a radio lies in a hand
export const HOLD = E(-2.35, -.55, -.75), RADIO = V(.034, -.066, .022), CALL = new THREE.Quaternion(-.715, .245, .422, .498).normalize();
const HEART = V(0, -.145, .012);      // what they hold in front of them is measured from the breastbone, not from up where the back bends
export function makeBody(J, who, act) {
  const { root } = J, fit = FIT[who] || FIT.josie, R = {}, inv = root.matrixWorld.clone().invert();
  for (const n in J.b) { const m = inv.clone().multiply(J.b[n].matrixWorld), p = V(), q = Q(), s = V(); m.decompose(p, q, s); R[n] = { p, q, parent: J.b[n].parent?.isBone ? J.b[n].parent.name : null, lp: J.b[n].position.clone() }; }
  const order = ['root', 'hips', 'spine', 'mid', 'chest', 'neck', 'head', 'jaw', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR', 'shoL', 'shoR', 'ftwL', 'ftwR', 'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR', 'pack', 'hairL', 'hairR', 'hairB', ...['L', 'R'].flatMap(s => FING.flatMap(f => [1, 2, 3].map(i => f + i + s)))];
  const D = {}, P = {}; for (const n of order) { D[n] = Q(); P[n] = R[n].p.clone(); } Object.assign(J, { D, P, R });
  const tq = Q(), tv = V(), hip = V(), H = R.hips.p.y;            // hip: how far a pose moves the middle of her
  // D[n]: how far bone n has turned from rest, in her space. joint positions follow from their parents
  function place(n) { const p = R[n].parent; if (!p || !D[p]) { P[n].copy(R[n].p); return; } P[n].copy(R[n].p).sub(R[p].p).applyQuaternion(D[p]).add(P[p]); if (n === 'hips') P[n].add(hip); }
  function commit() { for (const n of order) { const p = R[n].parent, pq = p && D[p] ? tq.copy(D[p]).multiply(R[p].q) : tq.copy(p ? R[p].q : I_); J.b[n].quaternion.copy(pq.invert()).multiply(D[n]).multiply(R[n].q); } J.b.hips.position.copy(P.hips).sub(P.root).applyQuaternion(tq.copy(R.root.q).invert()); }
  // which way each finger rolls up: about the line across her knuckles
  const CURL = {}, FIST = {}; for (const [n, s] of SIDES) { const k = V().copy(R['pinky1' + n].p).sub(R['index1' + n].p).normalize(), fd = V().copy(R['middle2' + n].p).sub(R['middle1' + n].p).normalize(), palm = V().crossVectors(k, fd).multiplyScalar(s).normalize(); FIST[n] = V().copy(R['middle1' + n].p).sub(R['hand' + n].p).addScaledVector(palm, .026).addScaledVector(fd, .012); for (const f of FING) CURL[f + n] = f === 'thumb' ? V().crossVectors(V().copy(R['thumb3' + n].p).sub(R['thumb1' + n].p).normalize(), V().copy(palm).multiplyScalar(.75).addScaledVector(k, .65).normalize()).normalize() : k.clone().multiplyScalar(s); }
  const X = V(), Y = V(), Z = V(), M = new THREE.Matrix4(), q1 = Q(), q2 = Q(), q3 = Q(), q4 = Q(), a1 = V(), a2 = V(), dir = V(), kn = V(), sd = V();
  const frame = (d, pole, q) => { Y.copy(d).normalize(); X.crossVectors(Y, pole).normalize(); Z.crossVectors(X, Y); M.makeBasis(X, Y, Z); return q.setFromRotationMatrix(M); };
  // the last bit of a limb's length is only reached slowly. a: how long that bit is
  const give = (d, L, a) => { const s = L * (1 - a); return d > s ? s + L * a * (1 - Math.exp(-(d - s) / (L * a))) : d; };
  // two bones reaching for a point; pole says which way the joint bends
  function reach(up, lo, end, target, pole, soft = 0, stretch = .998) {
    const l1 = a1.copy(R[lo].p).sub(R[up].p).length(), l2 = a2.copy(R[end].p).sub(R[lo].p).length(); dir.copy(target).sub(P[up]); let d = dir.length(); if (soft > .001) d = give(d, l1 + l2, soft); d = Math.min(d, (l1 + l2) * stretch); d = Math.max(d, Math.abs(l1 - l2) + .02); dir.normalize(); const c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), s = Math.sqrt(Math.max(0, 1 - c * c)), side = V().copy(pole).addScaledVector(dir, -pole.dot(dir)).normalize(); kn.copy(P[up]).addScaledVector(dir, l1 * c).addScaledVector(side, l1 * s); const e = V().copy(P[up]).addScaledVector(dir, d), rp = V(0, 0, end.startsWith('foot') ? 1 : -1);
    frame(a1, rp, q1).invert(); frame(sd.copy(kn).sub(P[up]), side, q2); D[up].copy(q2).multiply(q1); frame(a2, rp, q1).invert(); frame(sd.copy(e).sub(kn), side, q2); D[lo].copy(q2).multiply(q1); P[lo].copy(kn); P[end].copy(e); return e;
  }
  // a shoulder goes after a hand that is a little too far away, as shoulders do: four, five centimetres
  const ARM = {}; for (const [n] of SIDES) ARM[n] = V().copy(R['farm' + n].p).sub(R['uarm' + n].p).length() + V().copy(R['hand' + n].p).sub(R['farm' + n].p).length();
  // how far a bone has turned about its own length, against the one before it
  const AX = {}; for (const [n] of SIDES) { AX['uarm' + n] = V().copy(R['farm' + n].p).sub(R['uarm' + n].p).normalize(); AX['farm' + n] = V().copy(R['hand' + n].p).sub(R['farm' + n].p).normalize(); }
  function twist(a, b, ax, k, out, on = b) { q1.copy(a).invert().multiply(b); const d = q1.x * ax.x + q1.y * ax.y + q1.z * ax.z, u = wrap(2 * Math.atan2(d, q1.w)); return out.copy(on).multiply(q2.setFromAxisAngle(ax, u * k)); }
  const arm = n => [D['uarm' + n].clone(), D['farm' + n].clone(), D['hand' + n].clone()];
  // a hand goes from one place to another round its own shoulder, and in front of her
  const sl = (a, b, k) => { const c = cl(a.dot(b), -1, 1), t = Math.acos(c); return t < .02 || t > 3.12 ? V().copy(a).lerp(b, k).normalize() : V().copy(a).multiplyScalar(Math.sin((1 - k) * t)).addScaledVector(b, Math.sin(k * t)).normalize(); };
  const round = (n, A, B, k) => { const o = P['uarm' + n], a = V().copy(A).sub(o), b = V().copy(B).sub(o), la = a.length() || 1e-3, lb = b.length() || 1e-3; a.divideScalar(la); b.divideScalar(lb); const c = a.dot(b), m = V(n === 'L' ? .35 : -.35, -.1, .93).applyQuaternion(D.chest).multiplyScalar((1 - c) / 2).addScaledVector(c > -.99 ? sl(a, b, .5) : a, (1 + c) / 2).normalize(); return sl(sl(a, m, k), sl(m, b, k), k).multiplyScalar(mix(la, lb, k)).add(o); };
  // one arm lets go of what it was doing and does this instead, k of the way
  // the hand goes there through the air, the elbow swings round with it, and the wrist turns as far as it has to. hand: how the hand lies, or a way to find out once the arm is there
  const to = (n, k, hand, T, pole, firm = 0) => {
    if (k <= 0) return; const u = 'uarm' + n, f = 'farm' + n, h = 'hand' + n, q0 = arm(n), w0 = P[h].clone(), t = k < .999 ? round(n, w0, T, k) : V().copy(T), out = V().copy(pole).normalize();
    if (k < .999) { const e = V().copy(P[f]).sub(P[u]), d = V().copy(w0).sub(P[u]); e.addScaledVector(d, -e.dot(d) / Math.max(1e-6, d.lengthSq())).addScaledVector(tv.set(0, 0, -1).applyQuaternion(q0[0]), .03).normalize(); out.multiplyScalar(k).addScaledVector(e, 1 - k); }
    reach(u, f, h, t, out, .07 - .06 * firm); if (k < .999) [u, f].forEach((b, i) => { a1.copy(AX[b]).applyQuaternion(q0[i]); a2.copy(AX[b]).applyQuaternion(D[b]); D[b].copy(q3.setFromUnitVectors(a1, a2).multiply(q0[i]).slerp(D[b], k)); });
    const q = typeof hand === 'function' ? hand(D[f]) : hand; if (k >= .999) D[h].copy(q); else { q1.copy(q0[1]).invert().multiply(q0[2]); q2.copy(D[f]).invert().multiply(q); D[h].copy(D[f]).multiply(q1.slerp(q2, k)); }
    place(f); place(h);
  };
  // when what a hand is on is suddenly something else, the hand goes there from where it was
  const HO = {}; function follow(n, T, q, w, dt) {
    const o = HO[n] ||= { p: V(), q: Q(), a: V(), b: Q(), dp: V(), dq: Q(), u: 1, w: 0 }; if (o.w > .05 && (T.distanceTo(o.p) > .05 || q.angleTo(o.q) > .35)) { o.dp.copy(o.a).sub(T); o.dq.copy(o.b).multiply(q1.copy(q).invert()); if (o.dq.w < 0) o.dq.set(-o.dq.x, -o.dq.y, -o.dq.z, -o.dq.w); o.T = cl(.28 + o.dp.length() * .5, .3, .6); o.u = 0; }
    o.w = w; o.p.copy(T); o.q.copy(q); if (o.u < 1) { o.u = Math.min(1, o.u + dt / o.T); const e = 1 - ss(0, 1, o.u); T.addScaledVector(o.dp, e); T.z += .5 * o.dp.length() * e * (1 - e); q.premultiply(q1.identity().slerp(o.dq, e)); } o.a.copy(T); o.b.copy(q);
  }
  // an elbow or a knee that would have to be somewhere else all of a sudden goes there in its own time. p: how far it still is from where it should be, w: how fast that place was going round
  const SW = {}; function swivel(up, lo, end, dt, fresh) {
    const s = SW[up] ||= { a: V(), p: 0, v: 0, w: 0, ok: false }, d = V().copy(P[end]).sub(P[up]).normalize(), e = V().copy(P[lo]).sub(P[up]); e.addScaledVector(d, -e.dot(d)); const far = e.length(); if (far < 1e-4) return; e.normalize();
    if (fresh || !s.ok) { s.ok = true; s.p = s.v = s.w = 0; s.a.copy(e); return; } const m = V().copy(s.a).addScaledVector(d, -s.a.dot(d)), n = dt * 60;
    if (m.length() > .05) { m.normalize(); const j = Math.atan2(X.crossVectors(m, e).dot(d), m.dot(e)), g = wrap(j + s.p); if (2 * far * Math.abs(Math.sin(wrap(g - s.w * n) / 2)) > .012 * cl(n * n, .5, 4)) { s.p = wrap(cl(s.w, -.1, .1) * n - j); s.v = 0; s.w = 0; } else s.w = g / n; }
    const f = 13, j = s.v + f * s.p, x = Math.exp(-f * dt); s.p = (s.p + j * dt) * x; s.v = (s.v - f * j * dt) * x; if (Math.abs(s.p) < 1e-3) { s.p = s.v = 0; s.a.copy(e); return; }
    q1.setFromAxisAngle(d, s.p); s.a.copy(e).applyQuaternion(q1); P[lo].sub(P[up]).applyQuaternion(q1).add(P[up]); D[up].premultiply(q1); D[lo].premultiply(q1);
  }
  // ---- the legs of a recorded pose, hung on her own hips: where ankles come to be, which way knees point, how the feet lie. z: longer or shorter steps
  let TAUT = .993; const LEN = {}; for (const [n] of SIDES) LEN[n] = V().copy(R['shin' + n].p).sub(R['thigh' + n].p).length() + V().copy(R['foot' + n].p).sub(R['shin' + n].p).length();
  J.feet = put => put ? PUT : FT;
  const newLegs = () => ({ L: { a: V(), k: V(), f: Q(), t: Q() }, R: { a: V(), k: V(), f: Q(), t: Q() } }), LS = newLegs(), LA = newLegs(), LB = newLegs();
  function legs(p, z, o) { const hq = p.get('hips'), hp = V().copy(p.h).multiplyScalar(H).add(R.hips.p); for (const [n] of SIDES) { const l = o[n], t = V().copy(R['thigh' + n].p).sub(R.hips.p).applyQuaternion(hq).add(hp); q1.copy(hq).multiply(p.get('thigh' + n)); l.k.copy(R['shin' + n].p).sub(R['thigh' + n].p).applyQuaternion(q1).add(t); q1.multiply(p.get('shin' + n)); l.a.copy(R['foot' + n].p).sub(R['shin' + n].p).applyQuaternion(q1).add(l.k); l.k.addScaledVector(t, -.5).addScaledVector(l.a, -.5); l.f.copy(q1).multiply(p.get('foot' + n)); l.t.copy(p.get('toe' + n)); l.a.z *= z; } return o; }
  const mixLegs = (a, b, k) => { for (const [n] of SIDES) { const x = a[n], y = b[n]; x.a.lerp(y.a, k); x.k.lerp(y.k, k); x.f.slerp(y.f, k); x.t.slerp(y.t, k); } };
  // ---- feet. on the ground they stay where they are, whatever the rest of her does; in the air they go where the recording wants them.
  // standing, when she has turned or drifted away from them, one takes a step, then the other. it is the ball of the foot that stays
  const foot0 = () => ({ p: V(), t: V(), from: V(), yaw: 0, ty: 0, y0: 0, ox: 0, oz: 0, oy: 0, vx: 0, vz: 0, vy: 0, wx: 0, wz: 0, lx: 0, lz: 0, gx: 0, gz: 0, g: 0, gv: 0, s: -1, T: .3, h: .03, up: 0, tip: 0, on: 1, flat: 0, al: 0, at: 0, bx: 0, bz: 0, cx: 0, cz: 0, m: .16, my: .55, a0: 0, hi: 0, hv: 0, sx: 0, sz: 0, gy: 0, ux: 0, uz: 0, uy: 0 }), FT = { L: foot0(), R: foot0(), ok: false, x: 0, z: 0, calm: 0, walk: false, mx: 0, mz: 0 }, TOE = {}, HOME = { L: {}, R: {} }, fwd = V(), yawOf = q => { fwd.set(1, 0, 0).applyQuaternion(q); return Math.atan2(-fwd.z, fwd.x); };        // (from one side of the foot to the other: that still tells when its toes point straight down)
  const OFF = [['ox', 'vx'], ['oz', 'vz'], ['oy', 'vy']], BACK = [['bx', 'cx'], ['bz', 'cz']], glide = (f, L, k, e, dt) => { for (const [o, v] of L) { const j = f[v] + k * f[o]; f[o] = (f[o] + j * dt) * e; f[v] = (f[v] - k * j * dt) * e; } };
  for (const [n] of SIDES) TOE[n] = V().copy(R['toe' + n].p).sub(R['foot' + n].p);
  const turnOf = () => { const q = root.quaternion; return 2 * Math.atan2(q.y, q.w); }, begin = (f, up, yr = 0) => {
    f.s = 0; f.g0 = f.g; f.rise = 0; f.from.copy(f.p); f.y0 = f.yaw; f.dd = wrap(f.ty - f.yaw); f.up = up; f.a0 = f.tip + (f.heel || 0); const dx = f.t.x - f.p.x, dz = f.t.z - f.p.z, d = Math.hypot(dx, dz), dy = Math.abs(f.dd); f.T = cl(.35 + d * .5 + dy * .10, .34, .60) / (1 + .30 * cl(Math.abs(yr) - .6, 0, 1.6)); f.gx = f.gz = f.gy = f.sx = f.sz = 0;
    // one that is in the air goes on as fast as it was going: so it is there sooner, and up to 8 cm further on, if there is nothing to trip over. where that is not enough it swings a little too far and comes back, for no foot stops dead in the air
    const v = up > .004 ? Math.min(5, Math.hypot(f.wx, f.wz)) : 0; if (v > .05) {
      const l = Math.hypot(f.wx, f.wz), x = f.wx / l, z = f.wz / l, D = dx * x + dz * z; if (D > .02 && v * f.T > 3 * D) f.T = Math.max(.16, 3 * D / v); let more = cl(v * f.T / 3 - Math.max(0, D), 0, .08); if (more > .005) { const g = sole(f.t.x, f.t.z, f.ty), a = steep; if (Math.abs(sole(f.t.x + x * more, f.t.z + z * more, f.ty) - g) > .02 || Math.max(a, steep) > .03) more = 0; f.sx = x * more; f.sz = z * more; }
      const w = Math.min(v, 3.3 * Math.max(0, D + more) / f.T + 2.4); f.gx = x * w; f.gz = z * w; f.gy = cl(f.hv || 0, -3 * up / f.T, 1.2);
    }
    f.h = Math.max(.012 + cl(d * .22 + dy * .04, 0, .07) - up * .7, 0); };
  const under = (x, z) => { const y = root.position.y, l = level(), g = l?.ground?.(x, z); return g == null || Math.abs(g - y) > .58 ? y : l.solid ? l.solid.lies(x, -z, g) : g; };        // three steps at once, and no more
  // a foot stands as high as the highest thing under any part of it. ball, tip, both sides, heel (a shoe is a centimetre and a half longer than this, all round: it does not go up because it brushes something)
  const SOLE = [[.072, 0], [.032, .04], [.032, -.04], [-.158, .026], [-.158, -.026]], sole = (x, z, yaw) => { const s = Math.sin(yaw), c = Math.cos(yaw); let g = under(x, z), lo = g; for (const [f, w] of SOLE) { const h = under(x + s * f + c * w, z + c * f - s * w); if (h > g) g = h; if (h < lo) lo = h; } steep = g - lo; return g; }; let steep = 0;        // steep: how much higher one part of it stands than another
  // it turns on its ball. beside a step it moves away from that a little, so that its heel does not end up on top of it
  const pivot = (f, y) => { const s = Math.sin(y), c = Math.cos(y), free = k => sole(f.p.x + s * k, f.p.z + c * k, y) < f.g + .03; for (let k = 0; k < .21; k += .02) for (const e of k ? [k, -k] : [0]) if (free(e)) { f.p.x += s * e; f.p.z += c * e; f.yaw = y; return; } };
  // and nobody stands with a heel or a toe over the edge of a step: the foot goes on a little, or back a little, to where all of it lies
  // and nobody stops with one foot on a step and the other below it, as long as there is room for both of them up there (or down there)
  // (ahead, to the side, how much of her stands on that part. a heel that hangs over an edge a little is all right, toes in the next step are not)
  const LIES = [[.085, 0, .1], [.04, .045, .2], [.04, -.045, .2], [-.05, 0, .15], [-.11, 0, .15], [-.175, .03, .1], [-.175, -.03, .1]], ROOM = [[.11, 0], [.05, .07], [.05, -.07], [-.20, .04], [-.20, -.04]], settle = (f, rx, rz) => {
    const s = Math.sin(f.ty), c = Math.cos(f.ty), g = under(rx, rz), bad = k => { let hi = -9, m = 0; for (const a of LIES) { const h = under(f.t.x + s * (k + a[0]) + c * a[1], f.t.z + c * (k + a[0]) - s * a[1]); if (h > hi) hi = h; m += h * a[2]; } let v = Math.max(0, hi - m - .01) * 9 + Math.abs(hi - g) * 3; for (const a of ROOM) if (Math.abs(under(f.t.x + s * (k + a[0]) + c * a[1], f.t.z + c * (k + a[0]) - s * a[1]) - hi) > .04) v += .025; return v; };
    if (!(Math.hypot(f.t.x - f.jx, f.t.z - f.jz) < (f.s > .12 ? .12 : .006) && (g === f.jg || f.s > .12))) { f.jx = f.t.x; f.jz = f.t.z; f.jg = g; f.jw = 0; let least = bad(0); f.edge = least > .02; if (least > .07) for (let k = .015; k < .34; k += .015) for (const e of [-k, k]) { const v = bad(e) + k; if (v < least - 1e-6) { least = v; f.jw = e; } } } if (f.jw) { f.t.x += s * f.jw; f.t.z += c * f.jw; }
    if (f.edge) for (let i = 0, was = 0; i < 9; i++) { const h = (a, w) => under(f.t.x + s * a + c * w, f.t.z + c * a - s * w), y = h(0, 0) + .04, A = Math.max(h(-.18, .03), h(-.18, -.03)), B = Math.max(h(.09, 0), h(.04, .05), h(.04, -.05)), o = A > y && (B <= y || A > B + .03) ? 1 : B > y && (A <= y || B > A + .03) ? -1 : 0, back = was && o !== was; if (o && (!back || A > y && B > y)) { f.t.x += s * o * .005; f.t.z += c * o * .005; } if (!o || back) break; was = o; }        // (no room for all of it: then it is better on the lower one of the two)
    // nor with a shin in the side of it: beside a step there is room for the leg, too
    const y0 = under(f.t.x, f.t.z), by = w => Math.max(under(f.t.x - s * .12 + c * w, f.t.z - c * .12 - s * w), under(f.t.x + c * w, f.t.z - s * w)) > y0 + .05, l = by(.10), r = by(-.10); if (l !== r) for (let k = .02; k < .13; k += .02) { const o = l ? -k : k; if (!by(o + (l ? .10 : -.10))) { if (!by(o + (l ? -.10 : .10))) { f.t.x += c * o; f.t.z -= s * o; } break; } } };
  // and no foot goes into a wall, or a bicycle, or somebody: it stops in front of it, nearer to her. nor into the front of a step, as long as it is not up there yet. nor does a leg have a post between it and her
  function out(f, l, n, S, L, rx, rz, lift) {
    const s = Math.sin(f.yaw), c = Math.cos(f.yaw), y = root.position.y, up = Math.max(0, lift), hb = y + Math.max(0, f.hy) + up + .05, ha = y + l.a.y + up, hs = f.g + Math.max(0, f.hy + lift) + (f.s < 0 ? .05 : .02), dx = f.p.x - rx, dz = f.p.z - rz;
    const q = P['thigh' + n], ry = turnOf(), qx = q.x * Math.cos(ry) + q.z * Math.sin(ry), qz = q.z * Math.cos(ry) - q.x * Math.sin(ry);
    const step = k => { if (f.on && f.s < 0) return true; const x = rx + dx * k, z = rz + dz * k; return under(x + s * .085, z + c * .085) <= hs && under(x - s * .15, z - c * .15) <= hs; }, wall = k => { if (!L) return true; const x = rx + dx * k, z = rz + dz * k; if (!S.foot(x + s * .08, -z - c * .08, hb, L) || !S.foot(x - s * .15, -z + c * .15, ha, L)) return false; for (let t = .4; t < .9; t += .15) if (!S.foot(rx + qx + (dx * k - qx) * t, -rz - qz - (dz * k - qz) * t, y + .9 - .8 * t, L)) return false; return true; };
    const a = step(1), b = wall(1); if (a && b) return; for (let i = 1; i < 12; i++) for (const e of a ? [-.08] : [-.08, .08]) { let k = 1 + i * e; if (k > .1 && step(k) && wall(k)) { let o = k - e; for (let j = 0; j < 4; j++) { const q = (k + o) / 2; if (step(q) && wall(q)) k = q; else o = q; } f.p.x = rx + dx * k; f.p.z = rz + dz * k; return; } }
  }
  function plant(dt, on, walk, yr, rem) {
    const rx = root.position.x, rz = root.position.z, ry = turnOf(), c = Math.cos(ry), s = Math.sin(ry), far = !FT.ok || Math.hypot(rx - FT.x, rz - FT.z) > .5; FT.x = rx; FT.z = rz; FT.ok = true; FT.mx = FT.mz = 0; const ex = s * rem, ez = c * rem;        // ex, ez: what is left of the way until she stands still
    for (const [n, sg] of SIDES) { const f = FT[n], l = LS[n]; tv.copy(TOE[n]).applyQuaternion(l.f).add(l.a); f.hy = tv.y - R['toe' + n].p.y; const o = walk ? null : HOME[n], ox = o ? o.x : tv.x, oz = o ? o.z : tv.z, t0 = f.t.x, t1 = f.t.z, t2 = f.ty; f.t.set(rx + ox * c + oz * s, 0, rz - ox * s + oz * c); f.ty = ry + (o ? o.yaw : yawOf(l.f)); f.ux = f.uz = f.uy = 0; if (walk && FT.walk && !far) { f.ux = cl((t0 - f.t.x) / dt, -6, 6); f.uz = cl((t1 - f.t.z) / dt, -6, 6); f.uy = cl(wrap(t2 - f.ty) / dt, -6, 6); } if (walk) { f.qx = f.qz = 0; if (!on[sg > 0 ? 0 : 1] && ST[n].w > .001) { f.t.x += s * ST[n].e * ST[n].w; f.t.z += c * ST[n].e * ST[n].w; } } else { const x = f.t.x += ex, z = f.t.z += ez; settle(f, rx + ex, rz + ez); { const w = far || f.s < .12 ? 1e3 : 16, a = f.qx || 0, b = f.qz || 0; f.qx = damp(a, f.t.x - x, w, dt); f.qz = damp(b, f.t.z - z, w, dt); if (f.s < 0) { f.ox += a - f.qx; f.oz += b - f.qz; } } f.t.x = x + f.qx; f.t.z = z + f.qz; if (f.s >= 0) { f.t.x += f.sx; f.t.z += f.sz; } } if (far) { f.p.copy(f.t); f.yaw = f.ty; f.s = -1; f.ox = f.oz = f.oy = f.al = f.at = f.bx = f.bz = f.cx = f.cz = 0; f.lx = f.p.x; f.lz = f.p.z; f.g = under(f.p.x, f.p.z); f.gv = 0; } if (FT.walk && !walk) { if (!f.on) begin(f, Math.max(0, f.hi)); else { f.ox = f.p.x - f.t.x; f.oz = f.p.z - f.t.z; f.oy = wrap(f.yaw - f.ty); } } if (walk && !FT.walk) { f.ox = f.p.x - f.t.x; f.oz = f.p.z - f.t.z; f.oy = wrap(f.yaw - f.ty); f.m = Math.hypot(f.ox, f.oz); f.my = Math.abs(f.oy); } { const o = on[sg > 0 ? 0 : 1]; if (o || walk || far) f.wait = 0; f.on = o || (!walk && (Math.abs(yr) > .25 || f.wait) ? 1 : 0); } }        // (wait: she has just put it down. it stays there, until the one in the recording has been down, too)
    FT.walk = walk; FT.calm = Math.abs(yr) < .1 ? FT.calm + dt : 0; let best = null, most = 1; const air = Math.exp(-14 * dt);
    for (const [n] of SIDES) {
      const f = FT[n]; if (walk) f.s = -1; if (f.s >= 0) continue; if (!f.on && !walk && Math.hypot(f.ox, f.oz) > .03) { const o = FT[n === 'L' ? 'R' : 'L']; if (o.s < 0 || o.s > .72) { begin(f, Math.max(0, f.hi), yr); continue; } }        // far from where it should be: that is a step, not something to drag along the ground
      if (!f.on) { glide(f, OFF, 14, air, dt); if (walk) { const e = (f.t.x + f.ox - f.p.x) * s + (f.t.z + f.oz - f.p.z) * c; if (e < 0) { f.ox -= e * s; f.oz -= e * c; const w = f.vx * s + f.vz * c; if (w < 0) { f.vx -= w * s; f.vz -= w * c; } } } const x = f.t.x + f.ox, z = f.t.z + f.oz; if (walk || sole(x, z, f.yaw) < f.g + .03) { f.p.x = x; f.p.z = z; f.yaw = f.ty + f.oy; } continue; } f.vx = f.ux; f.vz = f.uz; f.vy = f.uy;        // (standing with her weight on the other one, she does not get this one caught on a kerb. and a foot that goes up starts from rest, however fast the recording is there already)
      let dx = f.p.x - f.t.x, dz = f.p.z - f.t.z, d = Math.hypot(dx, dz), dy = wrap(f.yaw - f.ty); if (walk) { const m = f.m = Math.max(.16, Math.min(d, f.m) - dt), my = f.my = Math.max(.55, Math.min(Math.abs(dy), f.my) - 3 * dt); if (d > m) { const x = f.t.x + dx * m / d, z = f.t.z + dz * m / d; if (d > .45 || sole(x, z, f.yaw) < f.g + .03) { f.p.x = x; f.p.z = z; } } if (Math.abs(dy) > my) pivot(f, f.ty + Math.sign(dy) * my); continue; }
      const e = Math.max(f.steep > .04 && d > .025 ? 1.01 : 0, d / .085, Math.abs(dy) / .50, FT.calm > 1.1 ? Math.abs(dy) / .24 : 0); if (e > most) { most = e; best = f; }
    }
    if (best && !(FT.L.s >= 0 && FT.L.s < .72) && !(FT.R.s >= 0 && FT.R.s < .72)) begin(best, 0, yr);
    const S = level()?.solid, tight = S && RM.d < .9 ? S.now(true, J) : null;
    for (const [n] of SIDES) {
      const f = FT[n], l = LS[n]; let lift = 0, tip = 0; if (f.s >= 0) { f.s += dt / f.T; const u = cl(f.s), e = ss((f.up ? 0 : .08) + .2 * (f.rise || 0), .90 + .04 * (f.rise || 0), u), lead = yr * f.T * (1 - u) * .5; f.p.lerpVectors(f.from, f.t, e); { const g = u * (1 - u) * (1 - u) * f.T; f.p.x += f.gx * g; f.p.z += f.gz * g; } const dd = wrap(f.ty + lead - f.y0); f.dd = dd + 2 * Math.PI * Math.round((f.dd - dd) / (2 * Math.PI)); f.yaw = f.y0 + f.dd * e; lift = Math.pow(Math.sin(Math.PI * Math.pow(u, .85)), 1.7) * f.h + f.up * (1 - ss(0, .8, u)) + f.gy * f.T * u * (1 - u) * (1 - u) - f.hy; tip = Math.pow(Math.sin(Math.PI * cl(u * 1.5)), 2) * .34 * cl(f.h / .05) - Math.pow(Math.sin(Math.PI * cl((u - .6) / .4)), 2) * .10 + f.a0 * (1 - ss(0, .4, u)); f.al = lift + f.hy; f.at = tip; if (f.s >= 1) { f.s = -1; f.yaw = wrap(f.yaw); f.al = f.at = 0; f.jg = null; f.wait = 1; } }
      else { f.flat = damp(f.flat, walk || !f.on ? .6 * ST.k : 1, 14, dt); f.al *= air; f.at *= air; lift = f.al - f.hy * f.flat; tip = f.at; } if (f.s >= 0) f.flat = 1;
      // (walking off in the middle of a step: what is left of it fades. and a foot that something held back does not snap to where it would be by now)
      const hx = f.p.x, hz = f.p.z; if (f.s < 0) f.bx = f.bz = f.cx = f.cz = 0; else if (f.bx || f.bz) { glide(f, BACK, 20, Math.exp(-20 * dt), dt); f.p.x += f.bx; f.p.z += f.bz; } const ux = f.p.x, uz = f.p.z; if (!far) out(f, l, n, S, tight, rx, rz, lift); if (f.s >= 0) { const x = f.p.x - ux, z = f.p.z - uz, d = Math.hypot(x, z), m = 3.6 * dt; if (d > m) { f.p.x = ux + x * m / d; f.p.z = uz + z * m / d; } f.bx = f.p.x - hx; f.bz = f.p.z - hz; if (Math.abs(f.bx) + Math.abs(f.bz) < 1e-3) f.bx = f.bz = f.cx = f.cz = 0; } const held = Math.hypot(hx - f.p.x, hz - f.p.z) > .004; f.wx = (f.p.x - f.lx) / dt; f.wz = (f.p.z - f.lz) / dt; f.lx = f.p.x; f.lz = f.p.z; f.ox = f.p.x - f.t.x; f.oz = f.p.z - f.t.z; f.oy = wrap(f.yaw - f.ty); f.tip = tip; { const h = lift + f.hy; f.hv = far ? 0 : (h - f.hi) / dt; f.hi = h; } const ax = l.a.x, az = l.a.z; q2.setFromAxisAngle(UPY, wrap(f.yaw - ry - yawOf(l.f))); l.f.premultiply(q2); l.k.applyQuaternion(q2); tv.copy(TOE[n]).applyQuaternion(l.f); {
        // over the edge of a step it lies flat. and she sees the next one coming: the foot is on its way up before it gets there. and however fast she goes, it is never lower than what it is above
        const up = f.s >= 0 || !f.on; let g0 = sole(f.p.x, f.p.z, f.yaw); f.steep = steep; if (walk || far || f.s >= 0) f.gl = null; else if (f.gl == null || g0 < f.gl + .03) f.gl = g0; else g0 = f.gl;        // (a foot that stands somewhere does not come up because its heel touches the step behind it)
         const e = Math.max(ss(.04, .10, steep), walk ? .75 * ST.k : 0); { const w = e > (f.st || 0) ? 24 : 16, d = (f.st || 0) - e, j = (f.sv || 0) + w * d, x = Math.exp(-w * dt); f.st = e + (d + j * dt) * x; f.sv = ((f.sv || 0) - w * j * dt) * x; } if (f.st > .01) { const y = tv.y; l.f.slerp(q1.setFromAxisAngle(UPY, yawOf(l.f)), f.st * .9); tv.copy(TOE[n]).applyQuaternion(l.f); l.a.y += y - tv.y; }
        if (tip) { const y = tv.y; l.f.multiply(q3.setFromAxisAngle(X.set(1, 0, 0), tip)); tv.copy(TOE[n]).applyQuaternion(l.f); if (tip > 0) l.a.y += y - tv.y; }
        let wx = f.wx, wz = f.wz, v = Math.hypot(wx, wz); const m = Math.max(1.6, 1.7 * (J.was || 0)); if (walk && v < m) { wx = s * m; wz = c * m; v = m; } const F = f.s >= 0 && g0 < f.g ? 18 : 30, lag = Math.min(.45, v * 2 / F) / (v || 1); let g = held ? Math.max(g0, sole(hx, hz, f.yaw)) : g0; if (f.s >= 0) { let w = g; for (const k of [.35, .7, 1]) w = Math.max(w, sole(hx + (f.t.x - hx) * k, hz + (f.t.z - hz) * k, f.ty)); if (f.s < .1) f.rise = ss(.03, .10, w - f.g0); g = Math.max(g, mix(f.g0, w, ss(0, .42, f.s))); } if (up && (walk || f.s >= 0)) { g = Math.max(g, sole(f.p.x + wx * lag * .5, f.p.z + wz * lag * .5, f.yaw)); for (let q = 0; q < .42; q += .07) { const a = lag + q / (v || 1); if (walk && a * v > ST[n].rest + .03) break; g = Math.max(g, sole(f.p.x + wx * a, f.p.z + wz * a, f.yaw) - q * 0.7); } } const j = f.gv + F * (f.g - g), k = Math.exp(-F * dt); f.g = g + (f.g - g + j * dt) * k; f.gv = (f.gv - F * j * dt) * k; if (!held) { const lo = g0 - Math.max(0, f.hy + lift); if (f.g < lo) { f.g = up ? lo : Math.min(lo, f.g + 2.5 * dt); if (f.gv < 0) f.gv = 0; } } l.a.y += f.g - root.position.y; } const x = f.p.x - rx, z = f.p.z - rz; l.a.x = x * c - z * s - tv.x; l.a.z = x * s + z * c - tv.z; l.a.y += lift; FT.mx += (l.a.x - ax) / 2; FT.mz += (l.a.z - az) / 2;
    }
  }
  // a leg that is not long enough: first the heel comes up, and the ball of the foot stays where it is
  // walking, it starts to a little before that
  function heel(n, up, WK = 0) {
    const f = FT[n], l = LS[n], q = P['thigh' + n], L = LEN[n] * TAUT, far = (x, y, z) => Math.hypot(x - q.x, y + up - q.y, z - q.z); const a = .034 * Math.max(cl(WK * 1.5), f.s >= 0 ? ss(0, .25, f.s) * (1 - ss(.75, 1, f.s)) : 0); let d0 = far(l.a.x, l.a.y, l.a.z); const G = a > .001 ? give(d0, L, a) : L; const still = f.s < 0 ? f.ha - f.heel : 0; f.ho = false; if (d0 <= G + 1e-6 && still <= 1e-3) return;
    const T = a1.copy(TOE[n]).applyQuaternion(l.f).add(l.a), most = -Math.max(0, f.tip) + (1 - ss(.02, .20, T.z - q.z)) * Math.min(.85, 1.15 + Math.asin(cl(fwd.set(0, 0, 1).applyQuaternion(l.f).y, -1, 1))), o = TOE[n];
    const w = a2.set(T.x - q.x, T.y + up - q.y, T.z - q.z), K = w.lengthSq() + o.lengthSq(), _ = w.applyQuaternion(q1.copy(l.f).invert()), A = w.y * o.y + w.z * o.z, B = w.z * o.y - w.y * o.z, far1 = Math.hypot(A, B), E1 = (K - G * G) / 2 - w.x * o.x, e1 = E1 / far1, c = .2; let th = d0 <= G + 1e-6 ? 0 : Math.min(most, Math.atan2(B, A) - (e1 < 1 ? Math.hypot(Math.acos(Math.max(-1, e1)), c) : c * Math.exp((1 - e1) / (c * c))));        // (c: as it gets to where turning it further brings nothing any more, it does not get there in a rush)
    // what is no longer needed of it goes by and by: a foot that has pushed off goes on pointing down for a moment, and a heel does not drop
    if (still > Math.max(0, th)) { th = still; f.ho = true; }
    if (th <= 0) return; l.f.multiply(q2.setFromAxisAngle(X.set(1, 0, 0), th)); l.a.copy(T).sub(a2.copy(TOE[n]).applyQuaternion(l.f)); f.heel += th;
  }
  // whatever else her feet were doing: that is where they are now
  const keep = () => { const ry = turnOf(), c = Math.cos(ry), s = Math.sin(ry), rx = root.position.x, rz = root.position.z; for (const [n] of SIDES) { const f = FT[n], v = P['toe' + n]; f.p.set(rx + v.x * c + v.z * s, 0, rz - v.x * s + v.z * c); f.yaw = ry + yawOf(D['foot' + n]); f.s = -1; f.on = 1; f.ox = f.oz = f.oy = f.wx = f.wz = 0; f.lx = f.p.x; f.lz = f.p.z; f.g = under(f.p.x, f.p.z); f.gv = 0; } FT.ok = true; FT.x = rx; FT.z = rz; FT.walk = false; };
  const sm = J.sm = { lean: 0, roll: 0, gz: 0, gx: 0, armR: 0, armL: 0, hair: V(), idle: 0, drop: 0, fx: 0, fz: 0, look: 0, cy: 0, cx: 0 }, sets = SETS[who] || SETS.josie, LONG = armsOf(R), mover = J.mover = new Mover(sets, LONG), gA = makePose(), gB = makePose(), gC = makePose(), eu = new THREE.Euler(), grip = new THREE.Vector2(.55, .55), held = { L: 0, R: 0 };
  let GAIT = GAITS[who] || GAITS.josie; J.gaits = (...a) => { GAIT = a; }; act.onGesture = (n, o) => speak.cue(J, mover, n, o); J.hang = (o, bone, p, q = Q()) => { const b = R[bone].q.clone().invert(); o.quaternion.copy(b).multiply(q); o.position.copy(p); if (bone === 'chest') o.position.add(HEART); o.position.applyQuaternion(b); J.b[bone].add(o); return o; }; J.front = p => V().copy(p).add(HEART).applyQuaternion(D.chest).add(P.chest);
  const ARMS = [0, 0, 1, 1, 0], clipOn = [1, 1], spring = (k, to, f, dt) => { const o = k + '_v', x = k + '_x'; sm[x] ??= to; const d = sm[x] - to, v = sm[o] || 0, j = v + f * d, e = Math.exp(-f * dt); sm[x] = to + (d + j * dt) * e; sm[o] = (v - f * j * dt) * e; if (Math.abs(to - sm[x]) < 5e-4 && Math.abs(sm[o]) < .005) { sm[x] = to; sm[o] = 0; } return sm[x]; };
  // towards something, without a jolt at the start or at the end
  const ease = (k, to, f, dt) => { const v = sm[k + '_v'] || 0, d = (sm[k] || 0) - to, j = v + f * d, e = Math.exp(-f * dt); sm[k] = to + (d + j * dt) * e; sm[k + '_v'] = (v - f * j * dt) * e; if (Math.abs(sm[k] - to) < 8e-4 && Math.abs(sm[k + '_v']) < .01) { sm[k] = to; sm[k + '_v'] = 0; } return sm[k]; };
  // arms mind what is beside them: a wall, a fence, her own legs. n: which arm, w: how far it is free to
  // RM: how much room there is round her just now, and which way is away from what is nearest
  const oo = { x: 0, y: 0 }, RM = { d: 9, x: 0, y: 0 }, bendTo = (n, at, L, x, y, z) => { a1.copy(at).sub(P[L[0] + n]); const l = a1.lengthSq(); a2.set(x, y, z); a2.addScaledVector(a1, -a2.dot(a1) / l); const m = a2.length(); if (m < 2e-4) return; X.crossVectors(a1, a2).normalize(); q1.setFromAxisAngle(X, Math.atan2(m, Math.sqrt(l))); for (const b of L) D[b + n].premultiply(q1); if (L.length > 2) place('farm' + n); place('hand' + n); };
  const tipOf = (n, o) => o.copy(R['middle1' + n].p).sub(R['hand' + n].p).applyQuaternion(D['hand' + n]).add(P['hand' + n]);
  const NARROW = [['uarm', .17, -.04], ['farm', .05, .16]];
  // how far into a wall a point is, and which way is out of it
  const IN = { S: null, L: [], H: [], free: false, c: 1, d: 0, rx: 0, rz: 0, x: 0, z: 0 };
  function into(at, need, U, n) {
    const { S, c, d, rx, rz } = IN, l = Math.hypot(at.x, at.z), ex = at.x * c + at.z * d, ey = at.x * d - at.z * c;
    // is there something between it and her? then it is on the wrong side, and comes back the way it went
    if (l > .2) for (let k = .18; k < l + .02; k += .03) if (S.spot(rx + ex * k / l, ey * k / l - rz, root.position.y + at.y)) { IN.x = -at.x / l; IN.z = -at.z / l; return Math.min(Math.max(l - k, 0) + need, .3); }
    let e = S.at(S.E, rx + ex, ey - rz, oo) - S.R + need; IN.x = oo.y * -d - oo.x * c; IN.z = oo.y * c - oo.x * d;
    // (that is where nobody can stand. how close it really is to her hand, up there, is another question)
    const X = rx + ex, Y = ey - rz; if (e > 0) { const g = S.near(X, Y, root.position.y + at.y, need + .05); e = Math.min(e, g > 0 ? need - g : need + .04); }
    const out = b => { if (b > e) { e = b; IN.x = oo.x * c + oo.y * d; IN.z = oo.x * d - oo.y * c; } }; if (IN.L.length && root.position.y + at.y < 1.1) out(S.inside(IN.L, X, Y, oo) + need);
    // an arm makes room for somebody who stands there, but not inside its own belly. and when they walk into an arm that is held out, it swings aside with them, and does not come out behind them
    let met = 0; for (const L of IN.H) {
      let b = S.inside(L, X, Y, oo) + need; if (b <= 0) continue; if (U) { const ux = rx + U.x * c + U.z * d, uy = U.x * d - U.z * c - rz, l = L[4] + need - b, cx = X - oo.x * l - ux, cy = Y - oo.y * l - uy, px = X - ux, py = Y - uy, a = Math.hypot(px, py), t = (cx * px + cy * py) / (a || 1); if (a > .12 && t > .08 && t < a) { const s = (cy * px - cx * py) / a, K = 'hs' + n, g = met = Math.abs(s) < .09 && sm[K] ? sm[K] : Math.sign(s) || 1; sm[K] = g; b = (L[4] + need - s * g) * a / t; oo.x = py / a * g; oo.y = -px / a * g; } }
      out(Math.min(b, Math.max(0, -belly(at, .03)), n ? Math.max(0, -belly(P['hand' + n], .035)) : 1));
    }
    if (U && !met) sm['hs' + n] = 0; return Math.min(e, .25);
  }
  // turning round or walking where it is narrow, she pulls her arms in. right up against a wall they just hang, and nobody waves one about where there is a wall
  function narrow(n, s, w, dt) {
    const S = IN.S = level()?.solid, ry = turnOf(), rx = IN.rx = root.position.x, rz = IN.rz = root.position.z, K = 'na' + n; IN.c = Math.cos(ry); IN.d = Math.sin(ry); IN.free = !!S && root.position.y - level().ground(rx, rz) < .4 && S.at(S.E, rx, -rz) < .1;
    // (she gets steered right up to things. the others stand where there is room for what they do)
    const near = IN.free ? RM.d : 9; IN.L = near < .6 ? S.now(false) : []; IN.H = near < .8 ? S.who(J, who !== 'josie') : []; const wants = IN.free ? ss(.05, .14, into(tipOf(n, sd), 0)) * w : 0, go = cl(Math.abs(J.yr || 0) * .8 + (J.going ? .5 : 0)), k = spring(K, IN.free ? Math.max(wants, ss(.66, .40, near) * go, who === 'josie' ? ss(.54, .44, near) * (1 - cl(mover.gw * 2)) : 0) : 0, J.yr ? 14 : wants > .1 ? 10 : 6, dt) * w;
    if (k > .01) for (const [b, x, z] of NARROW) { a1.copy(AX[b + n]).applyQuaternion(D[b + n]); q2.identity().slerp(q1.setFromUnitVectors(a1, a2.set(s * x, -1, z).normalize()), k * .9); for (const c of b === 'uarm' ? ['uarm', 'farm', 'hand'] : ['farm', 'hand']) D[c + n].premultiply(q2); place('farm' + n); place('hand' + n); }
  }
  function mind(n, s, w, dt) {
    const free = IN.free, U = P['uarm' + n], F = P['farm' + n], T = 'th' + n;
    // an elbow that sticks out goes round behind her, and the hand stays where it is
    let turn = 0; const ax = kn.copy(P['hand' + n]).sub(U).normalize(), u = a1.copy(F).sub(U); u.addScaledVector(ax, -u.dot(ax)); const r = u.length();
    if (free && r > .02) { const e = into(F, .10) * w, nx = IN.x, nz = IN.z; if (e > 0) { u.divideScalar(r); a2.crossVectors(ax, u); const nu = nx * u.x + nz * u.z, nv = nx * a2.x + nz * a2.z, g = Math.abs(nv) < .12 ? (V(0, -.3, -1).dot(a2) > 0 ? 1 : -1) : Math.sign(nv), go = g => { let best = 0; turn = 0; for (let t = .05; t < 1.9; t += .05) { const m = r * ((Math.cos(t) - 1) * nu + Math.sin(t) * g * nv); if (m > best + 1e-4) { best = m; turn = t * g; } else if (t > .4) break; if (m >= e) break; } return best; };
      // where it is now it stays, as long as another place is not much better: the way there may be through the wall
      const was = sm[T] || 0, now = Math.abs(was) > .25 ? r * ((Math.cos(was) - 1) * nu + Math.sin(was) * nv) : -1; if (go(g) < now + .05) turn = was; } }
    turn = sm[T] = damp(sm[T] || 0, turn, 15, dt); if (Math.abs(turn) > .004 && r > .01) { q1.setFromAxisAngle(ax, turn); D['uarm' + n].premultiply(q1); D['farm' + n].premultiply(q1); place('farm' + n); }
    // what is still in the wall comes out of it. an arm that points straight at the wall cannot: it goes down. W: how far elbow and hand are pushed away. that glides, it never jumps
    const W = J['wa' + n] ||= { q: [Q(), Q(), Q()], F: V(), H: V(), f: V(), h: V(), fv: V(), hv: V(), on: 0 }; if (free || W.on) {
      const arm = ['uarm', 'farm', 'hand'], H = P['hand' + n]; arm.forEach((b, i) => W.q[i].copy(D[b + n])); W.F.copy(F); W.H.copy(H);
      if (free) for (const [L, at, need] of [[arm, () => F, .07], [['farm', 'hand'], () => tipOf(n, sd), .05]]) for (let i = 0; i < 4; i++) { const e = into(at(), need, P['uarm' + n], n) * w, nx = IN.x, nz = IN.z; if (e < .004) break; const p = at(), o = P[L[0] + n], x = p.x - o.x, y = p.y - o.y, z = p.z - o.z, k = (x * nx + z * nz) ** 2 / (x * x + y * y + z * z); bendTo(n, p, L, nx * e, -1.3 * e * k, nz * e); }
      W.on = 0; for (const [o, v, to, from] of [[W.f, W.fv, F, W.F], [W.h, W.hv, H, W.H]]) { a1.copy(to).sub(from); const g = a1.length() > o.length() ? 44 : 14, e = Math.exp(-g * dt); a2.copy(o).sub(a1); b1.copy(v).addScaledVector(a2, g); o.copy(a2).addScaledVector(b1, dt).multiplyScalar(e).add(a1); v.addScaledVector(b1, -g * dt).multiplyScalar(e); if (o.length() > .001 || v.length() > .01) W.on = 1; }
      arm.forEach((b, i) => D[b + n].copy(W.q[i])); place('farm' + n); place('hand' + n); if (W.on) { bendTo(n, F, arm, W.f.x, W.f.y, W.f.z); a1.copy(W.H).add(W.h).sub(H); bendTo(n, H, ['farm', 'hand'], a1.x, a1.y, a1.z); } else { W.f.set(0, 0, 0); W.h.set(0, 0, 0); W.fv.set(0, 0, 0); W.hv.set(0, 0, 0); }
    }
    const h = tipOf(n, sd).lerp(P['hand' + n], .25), A = P['thigh' + n], B = P['shin' + n], K = 'pu' + n; a1.copy(B).sub(A); const t = cl(a2.copy(h).sub(A).dot(a1) / a1.lengthSq(), 0, 1); a2.copy(A).addScaledVector(a1, t); kn.copy(h).sub(a2); const need = (fit.thigh || .085) + .04 - kn.length(); kn.y = 0; kn.x += s * .03; kn.normalize(); const k = sm[K] = need > (sm[K] || 0) ? need : damp(sm[K] || 0, Math.max(0, need), 9, dt), o = J['pd' + n] ||= V(s, 0, 0); if (need > 0) o.copy(kn); if (k > .001) bendTo(n, h, ['uarm', 'farm', 'hand'], o.x * k * w, 0, o.z * k * w);
  }
  // a hand on a knee: it lies along the top of the leg, palm down, and the fingers go over the knee
  // whatever a hand is asked to do, it does not do it inside her legs
  function lap(T, k, gap = .05) { for (const [m] of SIDES) { const A = P['thigh' + m], B = P['shin' + m]; a1.copy(B).sub(A); const t = cl(a2.copy(T).sub(A).dot(a1) / a1.lengthSq(), 0, 1); a2.copy(A).addScaledVector(a1, t); kn.copy(T).sub(a2); const d = kn.length(), need = (fit.thigh || .085) + gap - d; if (need > 0 && d > .01) { kn.y += .04; kn.normalize(); T.addScaledVector(kn, need * k); } } }
  // a hand that holds something stays there; but the elbow goes round her sides and not through them. belly: how deep in her own middle a place is
  const TRUNK = ['hips', 'spine', 'mid', 'chest'], ROUND = fit.round || [.150, .135], b1 = V(), b2 = V(), b3 = V(), b4 = V(), b5 = V(), bo = V(), belly = (p, gap) => { let most = -1; for (let i = 0; i < 3; i++) { const A = P[TRUNK[i]]; b1.copy(P[TRUNK[i + 1]]).sub(A); const t = cl(b2.copy(p).sub(A).dot(b1) / b1.lengthSq(), 0, 1); b2.addScaledVector(b1, -t); const d = b2.length(); if (d > .3) continue; b5.copy(b2).applyQuaternion(q2.copy(D[TRUNK[i]]).invert()); const e = Math.hypot(b5.x / ROUND[0], b5.y / .135, b5.z / (b5.z > 0 ? ROUND[1] : .135)), v = e > .01 ? d / e + gap - d : .1 + gap; if (v > most) { most = v; bo.copy(b2); } } return most; };
  function slim(n, w, dt) {
    const U = P['uarm' + n], F = P['farm' + n], H = P['hand' + n], ax = kn.copy(H).sub(U).normalize(), u = a1.copy(F).sub(U); const m = u.dot(ax); u.addScaledVector(ax, -m); const r = u.length(), K = 'sl' + n; let turn = 0;
    if (r > .03) { a2.crossVectors(ax, u); const deep = t => { b3.copy(U).addScaledVector(ax, m).addScaledVector(u, Math.cos(t)).addScaledVector(a2, Math.sin(t)); let o = -1; for (const f of [0, .3, .6]) o = Math.max(o, belly(b4.copy(b3).lerp(H, f), .045 - .01 * f)); return o; }, d0 = deep(0); if (d0 > .012) { const g = (sm[K] || 0) < 0 ? -1 : 1; let best = d0; for (let t = .08; t < 1.7 && best > .012; t += .08) for (const k of [g, -g]) { const d = deep(t * k); if (d < best - 1e-4) { best = d; turn = t * k; if (d <= .012) break; } } } }
    turn = sm[K] = sm.cut ? turn * w : damp(sm[K] || 0, turn * w, 14, dt); if (Math.abs(turn) > .004 && r > .01) { q1.setFromAxisAngle(ax, turn); D['uarm' + n].premultiply(q1); D['farm' + n].premultiply(q1); place('farm' + n); }
  }
  // an arm that is free was recorded on somebody in a thin shirt. it stays on top of what this one has on
  const ALONG = [[0, .045], [.35, .042], [.7, .036], [1, .030], [1.5, .020]];
  function over(n, w, dt) {
    const F = P['farm' + n], H = P['hand' + n], K = 'ov' + n, o = J['od' + n] ||= { v: V(0, 0, 1), to: V(), f: 0 }, at = f => f > 1 ? tipOf(n, b3).lerp(H, 2 - f) : b3.copy(F).lerp(H, f); let e = 0, g_ = 0;
    for (const [f, g] of ALONG) { const d = belly(at(f), g) - .012; if (d > e) { e = d; g_ = f; o.to.copy(bo); } }
    if (e > 0) { o.to.y *= .3; const q = (sm[K] || 0) < .004 ? 1 : 1 - Math.exp(-11 * dt); o.f += (g_ - o.f) * q; o.v.lerp(o.to.normalize(), q).normalize(); }        // from one place on the arm to the next it slides
    const k = sm[K] = damp(sm[K] || 0, e, e > (sm[K] || 0) ? 26 : 9, dt); if (k > .001) bendTo(n, sd.copy(at(o.f)), ['uarm', 'farm', 'hand'], o.v.x * k * w, o.v.y * k * w, o.v.z * k * w);
  }
  // where she is looking: the eyes go first, the head comes after, and the shoulders a little, if it is far. much: how much of it there is, free: whether her back may turn with it
  function gaze(p, dt, st, much, free, ride, W_, br) {
    const t = J.t;
    let gy = 0, gx = 0, far = 9, has = !!st.look; for (const n of ['spine', 'mid', 'chest', 'neck']) place(n); D.neck.copy(D.chest).multiply(p.get('neck')); place('head'); D.head.copy(D.neck).multiply(p.get('head'));
    if (has) { tv.copy(st.look); root.worldToLocal(tv).sub(X.set(0, P.head.y + .04, P.head.z + .06)); far = tv.length(); gy = Math.atan2(tv.x, tv.z); gx = -Math.atan2(tv.y, Math.hypot(tv.x, tv.z)); if (Math.abs(gy) > 2.1) has = false; gy = cl(gy, -1.35, 1.35); gx = cl(gx, -.65, .6); } sm.look = damp(sm.look, has ? much : 0, 3.5, dt); const lk = sm.look;
    eu.setFromQuaternion(D.head, 'YXZ'); const cy = eu.y, cx = eu.x, cz = eu.z; sm.cy = damp(sm.cy, cy, 1.1, dt); sm.cx = damp(sm.cx, cx, 1.1, dt); if (!has) { gy = cl(cy, -1.2, 1.2) + cl(st.yawRate * .16, -.45, .45); gx = cx; } else gy += cl(st.yawRate * .10, -.3, .3); if (ride) gx = cl(gx - .06, -.6, .3);
    const jump = has ? Math.abs(gy - (sm.ogy ?? gy)) + Math.abs(gx - (sm.ogx ?? gx)) : 0; if (jump > .28) { if (Math.random() < .8) act.blink(); sm.wait = .09 + Math.random() * .08; } sm.ogy = gy; sm.ogx = gx; sm.wait = (sm.wait || 0) - dt; const part = has ? .60 + .30 * ss(.12, .8, Math.abs(gy)) : 1, hy = gy * part, hx = has ? gx * (.55 + (gx < 0 ? .37 : .25) * ss(.1, gx < 0 ? .42 : .5, Math.abs(gx))) : gx;
    for (const [k, w, f] of [['gz', hy, 6.2], ['gx', hx, 6.2]]) { const g = sm.wait > 0 ? sm['h' + k] ?? sm[k] : w; sm['h' + k] = g; sm['v' + k] = (sm['v' + k] || 0) + ((g - sm[k]) * f * f - (sm['v' + k] || 0) * 2 * f * .86) * dt; sm[k] += sm['v' + k] * dt; }
    const yaw = mix(cy, sm.gz + (cy - sm.cy) * .45, lk), pit = mix(cx, sm.gx + (cx - sm.cx) * .55, lk), tw_ = cl(yaw - cy, -1.1, 1.1) * (ride ? .3 : 1) * free, far_ = Math.sign(tw_) * Math.max(0, Math.abs(tw_) - .22); if (Math.abs(far_) > .001) { q3.setFromAxisAngle(UPY, far_ * .10); D.spine.premultiply(q3); D.mid.premultiply(q3.setFromAxisAngle(UPY, far_ * .20)); D.chest.premultiply(q3.setFromAxisAngle(UPY, far_ * .30)); for (const n of ['mid', 'chest', 'neck']) place(n); D.neck.copy(D.chest).multiply(p.get('neck')); }
    const h = act.head, sv = act.shiver > .02 ? act.shiver * (Math.sin(t * 61) * .6 + Math.sin(t * 47) * .4) * (.5 + .5 * Math.sin(t * 1.9)) : 0, calm = 1 - W_ * .5; q4.copy(D.neck).multiply(p.get('head')).invert(); D.head.copy(E(pit + h[0] + act.nod * .16 * (1 - ss(.15, .35, -sm.gx)) - br * .010 + (act.gig || 0) * -.05 + sv * .006 + .010 * sn(t * .47, 2.2) * calm, yaw + h[1] + (act.shake || 0) + sv * .010, cz * mix(1, .7, lk) + sm.roll * .3 + h[2] + act.tilt + sm.gz * .06 * lk));
    q4.premultiply(D.head); D.neck.premultiply(q3.identity().slerp(q4, .42)); place('head');
    return { gy: has ? gy : yaw, gx: has ? gx : pit, far };
  }
  // the whole body for this moment, except the eyes and the face
  const seen = V(1e6, 0, 0);
  // fingers: as they were recorded, or round what they hold. grip says how far they bend, wl and wr how much of that counts
  function fingers(p, wl, wr) {
    for (const [n, s] of SIDES) { const g = s > 0 ? grip.x : grip.y, w = cl(s > 0 ? wl : wr); for (const f of FING) { let q = D['hand' + n]; const c = CURL[f + n], th = f === 'thumb'; for (let i = 1; i < 4; i++) { const b = f + i + n; q3.copy(q).multiply(p.get(b)); if (w > .001) q3.slerp(q4.copy(q).multiply(tq.setFromAxisAngle(c, g * (th ? [.22, .16, .20][i - 1] : [.36, .42, .24][i - 1] * (1 + (FING.indexOf(f) - 2) * .07)))), w); D[b].copy(q3); q = D[b]; place(b); } } }
  }
  // backpack and hair lag a little behind, and sleeves and coat shoulders turn with the arm
  function trail(dt, st, W_, run, sit) {
    const t = J.t, ph = J.phase;
    const c2 = Math.cos(ph * 4 * Math.PI - .5), c1 = Math.sin(ph * 2 * Math.PI + .35), vy = c2 * W_ * mix(.03, .10, run); place('pack'); D.pack.copy(D.chest).multiply(E(vy * .7 + .02 * (st.swingV || 0) * sit, 0, -sm.roll * .6 + c1 * -.03 * W_)); const wind = .02 + .03 * sn(t * .9, 2);
    sm.hair.x = damp(sm.hair.x, sm.lean * .9 + run * .22 * W_ - (st.swingV || 0) * .5 * sit + vy * .8, 6, dt); sm.hair.y = damp(sm.hair.y, cl(-st.yawRate * .10, -.3, .3), 5, dt); for (const [n, a] of [['hairL', 1], ['hairR', -1], ['hairB', 0]]) { place(n); D[n].copy(D.head).slerp(D.chest, .42).multiply(E(-sm.gx * .3 + sm.hair.x * (n === 'hairB' ? .9 : .5) + wind * .4, 0, sm.hair.y + a * .03 + wind * .6 + .04 * Math.sin(ph * 12.57 + a) * W_)); }
    for (const [n] of SIDES) { twist(D['clav' + n], D['uarm' + n], AX['uarm' + n], -.72, D['sho' + n]); twist(D['farm' + n], D['hand' + n], AX['farm' + n], .5, D['ftw' + n], D['farm' + n]); place('sho' + n); place('ftw' + n); }
  }
  // ---- somebody else's whole movement, from its beginning to its end. it was fitted to this body and to this place beforehand, down to where hands and feet are; only where she looks is still her own business
  const TP = makePose(), WHOLE = NAMES.filter(n => !/\d/.test(n));
  function performed(K, dt, st) {
    const [x, y, z, gl, gr, wl, wr] = perform(K.n, K.t, TP), a = K.yaw || 0, c = Math.cos(a), s = Math.sin(a), own = mover.step(dt); root.rotation.set(0, a, 0); root.position.set(K.x + x * c + z * s, K.h + y - R.hips.p.y, K.z - x * s + z * c);
    if (K.top) { root.rotateX(K.tilt); tv.set(x, y - R.hips.p.y - K.top, z).applyQuaternion(root.quaternion); root.position.set(K.x + tv.x, K.h + K.top + tv.y, K.z + tv.z); }        // all of her hangs from up there, and swings
    hip.set(0, 0, 0); D.root.identity(); P.root.copy(R.root.p); for (const n of WHOLE) { D[n].copy(D[R[n].parent]).multiply(TP.get(n)); place(n); }
    sm.w_x = sm.w_v = J.w = J.run = J.was = sm.idle = 0; J.going = false; sm.hy = null; const o = gaze(TP, dt, st, K.look ?? 1, 0, null, 0, act.breath); grip.set(gl, gr); fingers(own, wl, wr); for (const [n] of SIDES) ball(n, BL[n]); return o;
  }
  // feet that stood somewhere go on standing there, until the one she plays lifts them
  const PUT = { L: { w: 0, x: 0, z: 0 }, R: { w: 0, x: 0, z: 0 }, n: '', ok: false }, ball = (n, o) => { const a = turnOf(), c = Math.cos(a), d = Math.sin(a), b = P['toe' + n], p = root.position; o.x = p.x + b.x * c + b.z * d; o.z = p.z - b.x * d + b.z * c; o.y = p.y + b.y; o.a = a + yawOf(D['foot' + n]); return o; }, BL = { L: {}, R: {} };
  function stayput(K, dt) {
    const a = turnOf(), c = Math.cos(a), d = Math.sin(a), at = root.position; let low = 0, any = false; PUT.t = PUT.n === K.n ? PUT.t + dt : 0; const fresh = 1 - ss(0, .4, PUT.t);
    for (const [n] of SIDES) {
      const f = PUT[n], b = BL[n]; if (PUT.n !== K.n) { f.ox = FT[n].p.x - b.x; f.oz = FT[n].p.z - b.z; f.oa = wrap(FT[n].yaw - b.a); f.x = b.x; f.z = b.z; f.y = b.y; f.w = PUT.ok && FT.ok && K.ease !== 0 && SHOWN[n].v < .3 && Math.hypot(f.ox, f.oz) < .28 && Math.abs(f.oa) < .7 ? 1 : 0; f.go = false; f.up = f.w && SHOWN[n].ok ? cl(SHOWN[n].y - b.y, -.08, .08) : 0; }
      if (!f.w) continue; if (Math.hypot(b.x - f.x, b.z - f.z) > .03 || b.y - f.y > .025) f.go = true; if (f.go) f.w = Math.max(0, f.w - dt / .32); const w = ss(0, 1, f.w), t = ball(n, {}), A = V(mix(t.x + f.ox * w, b.x + f.ox, w), mix(t.y, b.y + f.up * fresh, w), mix(t.z + f.oz * w, b.z + f.oz, w)), turn = wrap(b.a + f.oa - t.a) * w, q = f.q ||= Q();
      q.setFromAxisAngle(UPY, turn).multiply(D['foot' + n]); A.sub(at); tv.copy(TOE[n]).applyQuaternion(q); f.p = V(A.x * c - A.z * d, A.y, A.x * d + A.z * c).sub(tv); const u = P['thigh' + n], far = Math.hypot(f.p.x - u.x, f.p.z - u.z), L = Math.min(LEN[n] * .996, give(Math.hypot(far, u.y - f.p.y), LEN[n], .022)); { const need = u.y - f.p.y - Math.sqrt(Math.max(.01, L * L - far * far)); low = Math.max(low, need); if (need > .012) f.go = true; } any = true;        // (a leg that is at its end takes its foot along)
    }
    if (PUT.n !== K.n) PUT.low = 0; PUT.n = K.n; if (!any) return PUT.low = 0, false; low = PUT.low = damp(PUT.low, Math.min(Math.max(low, 0), .05), low > PUT.low ? 24 : 8, dt); if (low > 1e-4) for (const n of NAMES) P[n].y -= low;
    for (const [n] of SIDES) { const f = PUT[n]; if (!f.w) continue; const k = V().copy(P['shin' + n]).addScaledVector(P['thigh' + n], -.5).addScaledVector(P['foot' + n], -.5); k.add(tv.set(0, 0, .035 * (1 - ss(.012, .045, k.length()))).applyQuaternion(D['foot' + n])); q4.copy(D['foot' + n]).invert().multiply(D['toe' + n]); reach('thigh' + n, 'shin' + n, 'foot' + n, f.p, k.normalize()); D['foot' + n].copy(f.q); place('toe' + n); D['toe' + n].copy(f.q).multiply(q4); } return true;
  }
  // and from one to the other without a jump: what is left of how she just moved runs out by itself
  const EZ = new Ease(LONG), RQ = Q(); let F0 = makePose(), F1 = makePose(), F2 = makePose(), known = false;
  const SHOWN = { L: { at: V(), y: 0, v: 9, ok: false }, R: { at: V(), y: 0, v: 9, ok: false } }, read = f => { RQ.copy(root.quaternion).invert(); for (const n of NAMES) if (n !== 'hips') f.get(n).copy(D[R[n].parent]).conjugate().multiply(D[n]); f.get('hips').copy(root.quaternion).multiply(D.hips); f.h.copy(P.hips).applyQuaternion(root.quaternion).add(root.position); return f; };
  // a hand that rests on something while one movement runs over into the next stays where it is, whatever her back and her shoulders do meanwhile
  const REST = { L: { at: V(), to: V(), d: V(), on: false, ok: false }, R: { at: V(), to: V(), d: V(), on: false, ok: false } }, outside = (n, o) => o.copy(P['hand' + n]).applyQuaternion(root.quaternion).add(root.position);
  function lead(K, dt) {
    const f = read(F0);
    const n = K ? K.n : ''; if (n !== (sm.take || '')) { const T = K ? K.ease ?? .45 : sm.out ?? .5; if (!sm.take) REST.L.ok = REST.R.ok = false; sm.take = n; for (const [m] of SIDES) { const o = REST[m]; o.on = !!(K && o.ok && outside(m, tv).distanceTo(o.at) < .07); if (o.on) o.d.copy(o.at).sub(tv); } if (known && T > 0 && f.h.distanceTo(F1.h) < .9) EZ.begin(f, F1, F2, dt, T, true); else EZ.t = EZ.T; } if (K) sm.out = K.out;
    if (EZ.t < EZ.T) { for (const [m] of SIDES) if (REST[m].on) outside(m, REST[m].to); EZ.run(f, dt); D.hips.copy(RQ).multiply(f.get('hips')); P.hips.copy(f.h).sub(root.position).applyQuaternion(RQ); for (const n of NAMES) if (n !== 'hips') { D[n].copy(D[R[n].parent]).multiply(f.get(n)); place(n); }
      for (const [m] of SIDES) { const o = REST[m]; if (!o.on) continue; const k = V().copy(P['farm' + m]).addScaledVector(P['uarm' + m], -.5).addScaledVector(P['hand' + m], -.5).normalize(); tv.copy(o.to).addScaledVector(o.d, 1 - ss(0, 1, EZ.t / EZ.T)).sub(root.position).applyQuaternion(RQ); reach('uarm' + m, 'farm' + m, 'hand' + m, V().copy(tv), k); place('farm' + m); place('hand' + m); read(f); } }
    for (const [m] of SIDES) { outside(m, REST[m].at); REST[m].ok = !!K; }
    if (K) { if (stayput(K, dt)) read(f); keep(); } else PUT.n = ''; PUT.ok = true; for (const [n] of SIDES) { const o = SHOWN[n]; tv.copy(P['toe' + n]).applyQuaternion(root.quaternion).add(root.position); o.v = o.ok && dt > 0 ? Math.max(tv.distanceTo(o.at) / dt, damp(Math.min(o.v, 3), 0, 20, dt)) : 9; o.at.copy(tv); o.y = tv.y; o.ok = true; }
    F0 = F2; F2 = F1; F1 = f; known = true;
  }
  // ---- steps. one foot to each, whole feet on them, and never on an edge. ST: how much this is a staircase (k), up or down (up), and for each foot how much farther than usual it has to go (e), and how far it is on its way there (w)
  const ST = { k: 0, n: 2, up: 0, late: 1, L: { e: 0, w: 0, rest: 9 }, R: { e: 0, w: 0, rest: 9 } }, EDGES = [], LAND = {};
  // when in this way of walking each foot comes down, when it left, and how far in front of her it lands: a, the ankle, b, from there to the ball of the foot
  const lands = g => LAND[g] ||= (() => { const o = {}, N = 64, on = []; for (let i = 0; i <= N; i++) { gait(g, i / N, gC); on.push([...gC.on]); } SIDES.forEach(([n], j) => { let ph = 0, up = 0; for (let i = 0; i < N; i++) { if (!on[i][j] && on[i + 1][j]) ph = (i + 1) / N; if (on[i][j] && !on[i + 1][j]) up = (i + 1) / N; } gait(g, ph, gC); legs(gC, 1, LB); tv.copy(TOE[n]).applyQuaternion(LB[n].f); o[n] = { ph, up, a: LB[n].a.z, b: tv.z }; }); return o; })();
  return { FIST, FT, place, commit, sm, twist, update(dt, st) {
    const K = st.take; let o; if (K) { J.t += dt; FT.seen = seen.distanceTo(root.position) < .5; speak.step(J, mover, act, dt, st); o = performed(K, dt, st); seen.copy(root.position); } else o = moved(dt, st); lead(K, dt); trail(dt, st, K ? 0 : J.w, K ? 0 : J.run, K?.top ? 1 : 0); return o;
  } };
  // she stops, and a foot is on its way: if it can be there where she will stand, then this is the last step
  function last(st) { const ry = turnOf(), s = Math.sin(ry), c = Math.cos(ry), p = root.position; for (const [n] of SIDES) { const f = FT[n]; if (f.on || !FT.walk) continue; const d = Math.min(st.rem || 0, .45) + (HOME[n].z || 0) - ((f.p.x - p.x) * s + (f.p.z - p.z) * c); if (d > -.02 && d < .32) return true; } return false; };
  function moved(dt, st) {
    FT.seen = seen.distanceTo(root.position) < .5; seen.copy(root.position); { const S = level()?.solid, p = root.position; RM.d = S && p.y - level().ground(p.x, p.z) < .4 ? S.room(p.x, -p.z, RM, J) : 9; }
    J.yr = Math.abs(st.yawRate || 0) > .15 ? st.yawRate : 0; J.t += dt; const t = J.t, v = st.speed, ac = st.accel || 0, want = v > .12 && (J.going ? v > (st.to === 0 && ac < -.8 && J.run > .12 && last(st) ? 2.2 : .85) || ac > -.8 || (st.to || 0) > .35 : ac > .3 || (v > .3 && ac > -.2)); J.gt = (J.gt ?? 1) + dt; if (want !== !!J.going && (J.gt > .15 || v < .02)) { J.going = want; J.gt = 0; } const go = !!J.going, W_ = J.w = spring('w', go ? 1 : 0, go ? 15 : 12, dt), run = J.run = damp(J.run || 0, ss(2.0, 3.0, v), 7, dt); sm.idle = v > .1 || st.busy ? 0 : sm.idle + dt;
    const ride = st.ride;
    // ---- how fast she goes says how she goes: strolling, walking, hurrying, running, and everything between
    const still = v < .05 && W_ < .02, vg = still ? (sm.vg_x = v, sm.vg_v = 0, v) : spring('vg', v, 26, dt), vn = Math.max(vg, .35), vv = Math.max(vn, Math.min(st.to || 0, v + cl(ac, 0, 9) * .06)); const which = v => { let i = 0; while (i < GAIT.length - 2 && v > pace(GAIT[i + 1]) * H) i++; const a = pace(GAIT[i]) * H; return GAIT.length > 1 ? i + cl((v - a) / (pace(GAIT[i + 1]) * H - a)) : 0; }; let i = 0; // (from one way of going to the next without a corner in between. her arms take a little longer than her legs)
    const top = GAIT.length - 1; if (top) { for (const [k, f, to] of [['gi', 22, which(vv)], ['ga', 9, which(vn)]]) if (still) { sm[k + '_x'] = to; sm[k + '_v'] = 0; } else spring(k, to, f, dt); i = Math.min(sm.gi_x | 0, top - 1); sm.gk = ss(0, 1, sm.gi_x - i); } else sm.gk = sm.ga_x = 0; const g0 = GAIT[i], g1 = GAIT[i + 1] || g0, v0 = pace(g0) * H, v1 = pace(g1) * H, k01 = sm.gk, S0 = stride(g0) * H, S1 = stride(g1) * H; const own = mix(v0, v1, k01), S = climb(dt, go, v, g0, mix(S0, S1, k01) * Math.min(1.22, Math.pow(vn / own, vn < own ? .5 : .45)), S0); J.stride = S; J.prev = J.phase; if (go && W_ < .25 && !(J.was > .12)) { J.phase = setOff(g0, S / S0); J.prev = J.phase; } J.was = v; J.phase = (J.phase + (v > .05 ? v / S * ST.late : 0) * dt) % 1; const ph = J.phase;
    // ---- what the recorded people do
    speak.step(J, mover, act, dt, st); mover.be(ride && !(ride.down > .9) ? 'calm' : J.way || 'stand'); const p = mover.step(dt), WK = sm.wk = ride || W_ < .003 ? 0 : W_, SW = ride ? 0 : 1 - WK; legs(p, 1, LS); for (const [n] of SIDES) { const l = LS[n], o = HOME[n]; tv.copy(TOE[n]).applyQuaternion(l.f).add(l.a); o.x = tv.x; o.z = tv.z; o.yaw = yawOf(l.f); } clipOn[0] = p.on[0]; clipOn[1] = p.on[1];
    if (WK > 0) { gait(g0, ph, gA); legs(gA, S / S0, LA); if (k01 > .001) { gait(g1, ph, gB); legs(gB, S / S1, LB); blend(gA, gB, k01); mixLegs(LA, LB, k01); } const ia = Math.min(sm.ga_x | 0, top - 1), ka = ss(0, 1, sm.ga_x - ia); if (top && Math.abs(sm.ga_x - sm.gi_x) > .02) { blend(gA, gait(GAIT[ia], ph, gB), ARMS); if (ka > .001) blend(gA, gait(GAIT[ia + 1], ph, gB), [0, 0, ka, ka, 0]); } blend(p, gA, [WK, WK * (1 - .3 * mover.gw), WK, WK, WK]);
      // who walks has a foot on the ground for longer than who runs. but one that is on its way already does not come down in the middle of it only because she goes slower now
      if (FT.walk) SIDES.forEach(([n], j) => { if (!gA.on[j] || FT[n].on) return; const a = ((ph - lands(g0)[n].ph) % 1 + 1) % 1; if (a > .14 && a < .88) gA.on[j] = 0; }); }
    mover.hands(p, dt, WK);
    // ---- hips
    sm.lean = damp(sm.lean, cl(st.accel || 0, -3, 3) * .016 + .02 * run * W_, 7, dt); sm.roll = damp(sm.roll, cl(-st.yawRate * v * .035, -.14, .14), 6, dt); D.root.identity(); P.root.copy(R.root.p); hip.copy(p.h).multiplyScalar(H); D.hips.copy(p.get('hips')).premultiply(E(sm.lean, 0, sm.roll * .6));
    // right in front of something she takes small steps: nobody puts a knee into a railing
    { const ry = turnOf(), e = RM.d < .55 ? cl(Math.cos(ry) * RM.y - Math.sin(ry) * RM.x) * (1 - ss(.36, .55, RM.d)) : 0; sm.front = damp(sm.front || 0, e, 14, dt); } if (WK > 0) mixLegs(LS, LA, WK * (1 - .75 * sm.front));
    if (SW + WK > .02) plant(dt, go && WK > 0 ? gA.on : clipOn, go && WK > 0, st.yawRate || 0, Math.min(st.rem || 0, .45)); else FT.ok = false;
    // standing, her weight goes where her feet are
    sm.fx = damp(sm.fx, cl(FT.mx, -.12, .12) * .8 + (FT.L.s >= 0 ? -.022 : FT.R.s >= 0 ? .022 : 0), 6, dt); sm.fz = damp(sm.fz, cl(FT.mz, -.12, .12) * .8, 6, dt); hip.x += sm.fx * SW; hip.z += sm.fz * SW;
    // but not into the wall beside her
    { const ry = turnOf(), c = Math.cos(ry), d = Math.sin(ry), nx = RM.x * c + RM.y * d, nz = RM.x * d - RM.y * c, e = RM.d < .6 && !ride ? Math.max(0, -hip.x * nx - hip.z * nz - Math.max(0, RM.d - .33)) : 0; sm.wx = damp(sm.wx || 0, e * nx, 14, dt); sm.wz = damp(sm.wz || 0, e * nz, 14, dt); hip.x += sm.wx; hip.z += sm.wz; }
    // on the saddle ; when it goes hard she comes forward and the bicycle swings under her ; stopped, she is off it, astride, with her weight on one foot
    if (ride) { const h = ride.stand || 0, d = ride.down || 0, w = (ride.sway || 0) * .85, c = Math.sin(ride.crank) * ride.pedal; hip.set(c * .010, .972 + .02 * h - .006 * h * Math.cos(2 * ride.crank), -.265 + .07 * h); hip.lerp(tv.set(.055, .862, .01), d); hip.x += w * hip.y; hip.sub(R.hips.p); D.hips.copy(E(mix(.20 + .12 * h, .06, d), 0, c * .025 - w + .06 * d)); }
    place('hips');
    // no leg is longer than it is: if a foot is too far off, she comes down to it
    // on the move her knees are never quite straight. standing about she puts her weight on one leg, and that one is
    { const k = SW > .98 && WK < .02 && FT.L.s < 0 && FT.R.s < 0 && FT.L.on && FT.R.on ? 1 : 0; sm.tall = damp(sm.tall || 0, k, k ? 3 : 14, dt); TAUT = .993 + .0055 * sm.tall; }
    for (const n in HOME) { const f = FT[n]; const h = f.heel || 0, v = f.ho ? f.hw : FT.dt ? (h - (f.h0 || 0)) / FT.dt : 0, j = v + 18 * h, e = Math.exp(-18 * dt); f.h0 = h; f.ha = (h + j * dt) * e; f.hw = (v - 18 * j * dt) * e; f.heel = 0; } FT.dt = dt; if (SW + WK > .02 && !ride) { let dn = 0; for (const [n] of SIDES) { place('thigh' + n); heel(n, (n === 'L' ? st.stepL : st.stepR) || 0, WK); const a = LS[n].a, q = P['thigh' + n], dx = a.x - q.x, dz = a.z - q.z, up = a.y + ((n === 'L' ? st.stepL : st.stepR) || 0), L = Math.min(LEN[n] * TAUT, give(Math.hypot(dx, dz, q.y - up), LEN[n], .022 - .016 * sm.tall)), y = up + Math.sqrt(Math.max(.01, L * L - dx * dx - dz * dz)); dn = Math.max(dn, q.y - y); } dn = Math.min(dn, mix(.2, .014, cl(WK * 2))); sm.drop = damp(sm.drop, dn, dn > sm.drop ? 26 : 7, dt); hip.y -= Math.max(sm.drop, dn - .014);
      // coming to a stop her knees give, and take it
      const soft = !go || ac < -2; if (sm.hy == null || Math.abs(sm.hy - hip.y) > .25) { sm.hy = hip.y; sm.hv = sm.ho = 0; } else if (soft) { const f = 26, d = sm.hy - hip.y, j = sm.hv + f * d, e = Math.exp(-f * dt); sm.hy = hip.y + (d + j * dt) * e; sm.hv = (sm.hv - f * j * dt) * e; sm.ho = sm.hy - hip.y; } else { sm.ho = (sm.ho || 0) * Math.exp(-14 * dt); sm.hv = (hip.y + sm.ho - sm.hy) / dt; sm.hy = hip.y + sm.ho; }
      hip.y = sm.hy; place('hips'); for (const [n] of SIDES) { place('thigh' + n); heel(n, (n === 'L' ? st.stepL : st.stepR) || 0, WK); } } else sm.hy = null;
    // ---- back
    const br = act.breath, ln = act.lean + .085 * ST.up * WK, rs = q3.copy(p.get('spine')).multiply(E(ln * .5 + .006 * br + fit.back[0], 0, sm.roll * .3)); D.spine.copy(D.hips).multiply(rs); D.mid.copy(D.spine).multiply(p.get('mid')).multiply(E(ln * .5 + .004 * br + fit.back[1], 0, 0)); D.chest.copy(D.mid).multiply(p.get('chest')).multiply(E(ln * .3 - .020 * br + fit.back[2], 0, 0));
    if (ride) { const h = ride.stand || 0, d = ride.down || 0, w = (ride.sway || 0) * .85, c = Math.sin(ride.crank) * ride.pedal; D.spine.copy(E(mix(.33 + .17 * h, .10, d), 0, -w)).multiply(q3.identity().slerp(p.get('spine'), .4)); D.chest.copy(E(mix(.42 + .20 * h, .14, d) + .010 * br, -ride.steer * .12 + c * .03, -w - c * .012)).multiply(q3.identity().slerp(p.get('chest'), .4)); D.mid.copy(D.spine).slerp(D.chest, .5); }
    const { gy, gx, far } = gaze(p, dt, st, 1, 1, ride, W_, br);
    // ---- shoulders
    const up0 = (act.sh || 0) * .34 + br * .020 + fit.sh; for (const [n, s] of SIDES) { place('clav' + n); const c = q3.copy(D.chest).multiply(p.get('clav' + n)); D['uarm' + n].copy(c).multiply(p.get('uarm' + n)); D['clav' + n].copy(c).multiply(E(0, -s * .10 * Math.max(0, act.sh), s * cl(up0 + (st['shrug' + n] || 0), -.25, .7))); }
    // ---- legs
    for (const [n, s] of SIDES) {
      place('thigh' + n); const l = LS[n], A = l.a, fq = l.f, f0 = R['foot' + n].p, pole = l.k.addScaledVector(fwd.set(s * .05, 0, 1).applyQuaternion(q3.identity().slerp(fq, .3)), .02); let toe = (FT[n].tip > 0 ? -FT[n].tip * .95 * SW : 0) - (FT[n].heel || 0) * .95; A.y += (n === 'L' ? st.stepL : st.stepR) || 0; if (toe) l.t.multiply(E(toe, 0, 0)); pole.normalize();
      if (ride) { const a = ride.crank + (s > 0 ? 0 : Math.PI), py = .30 + .155 * Math.sin(a), pz = -.08 + .155 * Math.cos(a), tilt = .16 - .20 * Math.cos(a + .5); fq.copy(E(tilt, s * .04, 0)); A.set(s * .115, py + .018, pz + .02).sub(tv.copy(TOE[n]).applyQuaternion(fq)); if (ride.down && s > 0) { A.lerp(tv.set(.27, f0.y + .027, .03), ride.down); fq.slerp(E(0, .22, .10), ride.down); } pole.set(s * .10, .3, 1); l.t.identity(); }
      { const f = FT[n]; f.free = damp(f.free || 0, f.s >= 0 || !f.on ? 1 : 0, 20, dt); reach('thigh' + n, 'shin' + n, 'foot' + n, A, pole, ride ? .07 : .04 * f.free * cl(SW + WK), ride ? .998 : TAUT); } swivel('thigh' + n, 'shin' + n, 'foot' + n, dt, !FT.seen); D['foot' + n].copy(fq); place('toe' + n); D['toe' + n].copy(fq).multiply(l.t);
    }
    { if (SW + WK < .02) { for (const [n] of SIDES) place('toe' + n); keep(); } }
    // ---- arms
    const hold = st.hold, aR = ease('armR', hold === 'walkie' ? 1 : 0, 9.5, dt), strap = ease('armL', hold === 'strap' ? 1 : 0, 6.5, dt); held.L = Math.max(strap, ride ? 1 : 0); held.R = Math.max(aR, ride ? 1 : 0);
    for (const [n, s] of SIDES) {
      place('uarm' + n); D['farm' + n].copy(D['uarm' + n]).multiply(p.get('farm' + n));
      // a coat is thicker than what they wore: an arm that hangs hangs a little further out
      { tv.copy(AX['uarm' + n]).applyQuaternion(D['uarm' + n]).applyQuaternion(q1.copy(D.chest).invert()); const dn = ss(.55, .95, -tv.y) * (1 - .6 * ss(.10, .35, Math.abs(tv.z))); if (dn > .001) { q3.copy(D.chest).multiply(E(0, 0, s * fit.out * dn)).multiply(q1); D['uarm' + n].premultiply(q3); D['farm' + n].premultiply(q3); } }
      place('farm' + n); place('hand' + n); D['hand' + n].copy(D['farm' + n]).multiply(p.get('hand' + n)); const go = n === 'R' ? aR : strap; if (go > .001) {
        // the radio at her mouth: the way she holds it in the yard, where that is a performance
        if (n === 'R') { const hq = D.head.clone().slerp(D.chest, .25); to('R', go, hq.clone().multiply(CALL), V(-.145, -.092, .188).applyQuaternion(hq).add(P.head), V(-.42, -.88, .02)); }
        else { const hand = D.chest.clone().multiply(HOLD), T = V(...(fit.strap || [.108, .100, .138])).applyQuaternion(D.chest).add(P.chest).sub(V().copy(FIST.L).applyQuaternion(hand)); to('L', go, hand, T, V(.75, -.75, -.35)); } }
      if (ride) { const c = Math.cos(ride.steer), sn_ = Math.sin(ride.steer), hx = s * .305, hz = -.265, hand = E(0, ride.steer, 0).multiply(E(-1.12, 0, 0)).multiply(E(0, s * -1.15, 0)); to(n, n === 'R' ? 1 - aR : 1, hand, V(hx * c + hz * sn_, .996, .33 - hx * sn_ + hz * c).sub(V().copy(FIST[n]).applyQuaternion(hand)), V(s * mix(.55, .22, ride.down || 0), mix(-.75, -.45, ride.down || 0), mix(-.55, -1, ride.down || 0))); }
      const h = st.hands?.[n], K = 'h' + n; if (h) sm['T' + n] = h; ease(K, h ? 1 : 0, (h?.k || 6) * 1.6, dt); const g = sm['T' + n]; if (!(sm[K] > .002 && g)) { if (HO[n]) HO[n].w = 0; } else { const T = V(...g.p), hq = g.q.clone(); if (g.of) { if (g.of === 'chest') T.add(HEART); T.applyQuaternion(D[g.of]).add(P[g.of]); hq.premultiply(D[g.of]); } lap(T, .5); follow(n, T, hq, sm[K], dt); to(n, sm[K], hq, T, V(...(g.pole || [s * .7, -.8, -.3]))); held[n] = Math.max(held[n], sm[K]); }
      { const w = 1 - cl(Math.max(held[n], n === 'R' ? aR : strap)); if (w > .01) { narrow(n, s, w, dt); over(n, w, dt); mind(n, s, w, dt); } if (w < .99 || Math.abs(sm['sl' + n] || 0) > .004) slim(n, 1 - w, dt); }
      swivel('uarm' + n, 'farm' + n, 'hand' + n, dt, !FT.seen || sm.cut); if (n === 'R') sm.cut = 0;
    }
    // ---- fingers: as they were recorded, or round what they hold
    grip.set(2.9, mix(2.9, 2.1, aR)); if (ride) { grip.x = 2.5; grip.y = mix(2.5, 2.1, aR); } if (sm.hL > .01 && sm.TL?.grip != null) grip.x = mix(grip.x, sm.TL.grip, sm.hL); if (sm.hR > .01 && sm.TR?.grip != null) grip.y = mix(grip.y, sm.TR.grip, sm.hR);
    fingers(p, held.L, held.R); return { gy, gx, far };
  }
  function climb(dt, go, v, g, S, S0) {
    ST.late = 1; for (const [n] of SIDES) { if (FT[n].on || !go) ST[n].w = 0; ST[n].rest = 9; } if (!go) { ST.k = damp(ST.k, 0, 8, dt); ST.up = damp(ST.up, 0, 5, dt); return S; }
    const ry = turnOf(), E = steps(root.position.x, root.position.z, Math.sin(ry), Math.cos(ry), EDGES); let tread = 0, way = 0; for (let i = 1; i < E.length; i++) if (E[i][1] * E[i - 1][1] > 0 && E[i][0] - E[i - 1][0] < .6 && E[i][0] - E[i - 1][0] > .18 && E[i - 1][0] < S * .5 && E[i][0] > -.15) { tread = E[i][0] - E[i - 1][0]; way = Math.sign(E[i][1]); break; }
    if (tread) ST.tread = tread; ST.n = spring('two', v > 1.25 ? 4 : 2, 13, dt); ST.k = damp(ST.k, tread ? 1 : 0, 7, dt); ST.up = damp(ST.up, way > 0 ? 1 : way < 0 ? .3 : 0, 5, dt); if (ST.k > .01 && ST.tread) S = mix(S, ST.tread * ST.n, ST.k); if (!E.length) return S;
    const l = lands(g), z = S / S0; for (const [n] of SIDES) {
      const q = l[n], away = ((J.phase - q.up) % 1 + 1) % 1, whole = ((q.ph - q.up) % 1 + 1) % 1, f = ST[n]; if (away > whole) continue; if (away < .12 * whole || f.two == null) f.two = v > 1.25;
      // where it would come down by itself ; and from the step the other foot is on it goes to the next one, not two at once (unless she runs), and never back
      const on = p => (p.x - root.position.x) * Math.sin(ry) + (p.z - root.position.z) * Math.cos(ry), to = (whole - away) * S, at = to + q.a * z + q.b, count = k => { let i = 0; while (i < E.length && E[i][0] < k) i++; return i; }, from = count(on(FT[n === 'L' ? 'R' : 'L'].p)), i = cl(count(at), from, from + (f.two ? 2 : 1));
      // there, the whole foot has room: from edge to edge, heel and toes
      const a = i ? E[i - 1][0] : -9, b = i < E.length ? E[i][0] : 9, lo = a + (i && E[i - 1][1] > 0 ? .15 : .19), hi = b - (i < E.length && E[i][1] > 0 ? .11 : .07), e = cl((lo > hi ? (lo + hi) / 2 : cl(at, lo, hi)) - at, -.42, .26), u = away / whole;
      f.e = u < .12 ? e : damp(f.e, e, 12, dt); f.w = ss(.10, .80, u); f.rest = Math.max(0, at + f.e - on(FT[n].p)); ST.late = cl(1 - f.e * 2.2 * (1 - ss(.7, 1, u)), .7, 1.35);
    } return S;
  }
  // the first step: which moment of the walk is most like how the feet are standing now?
  function setOff(g, z) {
    if (!FT.ok) return .27; let best = 9, at = .27; const ry = turnOf(), c = Math.cos(ry), s = Math.sin(ry);
    for (let i = 0; i < 26; i++) { const ph = .10 + .40 * (i % 13) / 12 + (i > 12 ? .5 : 0); gait(g, ph, gC); legs(gC, z, LB); let e = 0; for (const [n] of SIDES) { const f = FT[n], x = f.p.x - root.position.x, y = f.p.z - root.position.z, on = gC.on[n === 'L' ? 0 : 1]; tv.copy(TOE[n]).applyQuaternion(LB[n].f).add(LB[n].a); e += Math.hypot(tv.x - x * c + y * s, 1.5 * (tv.z - x * s - y * c)) * (on ? 1 : .5) + (on ? 0 : .5 * Math.max(0, tv.y - R['toe' + n].p.y)); } if (e < best) { best = e; at = ph; } }
    return at;
  }
}
