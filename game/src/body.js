// A body that moves. underneath, what the recorded people do; over it whatever this moment needs: feet that stay where they were put, hands on things, a saddle, a ledge, somebody to look at.
// Everything is worked out in her own space (x her left, y up, z forward).
import * as THREE from 'three';
import { Mover, sample, gait, blend, makePose, stride, pace } from './moves.js';
import { SETS, GAITS, FIT, speak } from './manner.js'; import { level } from './world.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), E = (x, y, z, o = 'YXZ') => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, o));
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), sn = (t, s) => Math.sin(t + s) * .6 + Math.sin(t * 1.73 + s * 2.1) * .4, UPY = V(0, 1, 0), I_ = Q();
export const FING = ['thumb', 'index', 'middle', 'ring', 'pinky'], SIDES = [['L', 1], ['R', -1]];
// a hand laid flat on something, fingers forward; her left hand on a strap; where a radio lies in a hand
export const FLAT = s => new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), s * 1.45).multiply(new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), -1.42)), HOLD = E(-2.35, -.55, -.75), RADIO = V(.034, -.066, .022);
const HEART = V(0, -.145, .012);      // what they hold in front of them is measured from the breastbone, not from up where the back bends
export function makeBody(J, who, act) {
  const { root } = J, fit = FIT[who] || FIT.josie, R = {}, inv = root.matrixWorld.clone().invert();
  for (const n in J.b) { const m = inv.clone().multiply(J.b[n].matrixWorld), p = V(), q = Q(), s = V(); m.decompose(p, q, s); R[n] = { p, q, parent: J.b[n].parent?.isBone ? J.b[n].parent.name : null, lp: J.b[n].position.clone() }; }
  const order = ['root', 'hips', 'spine', 'mid', 'chest', 'neck', 'head', 'jaw', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR', 'shoL', 'shoR', 'ftwL', 'ftwR', 'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR', 'pack', 'hairL', 'hairR', 'hairB', ...['L', 'R'].flatMap(s => FING.flatMap(f => [1, 2, 3].map(i => f + i + s)))];
  const D = {}, P = {}; for (const n of order) { D[n] = Q(); P[n] = R[n].p.clone(); } Object.assign(J, { D, P, R });
  const tq = Q(), tv = V(), hip = V(), H = R.hips.p.y, HK = H / .857;            // hip: how far a pose moves the middle of her
  // D[n]: how far bone n has turned from rest, in her space. joint positions follow from their parents
  function place(n) { const p = R[n].parent; if (!p || !D[p]) { P[n].copy(R[n].p); return; } P[n].copy(R[n].p).sub(R[p].p).applyQuaternion(D[p]).add(P[p]); if (n === 'hips') P[n].add(hip); }
  function commit() { for (const n of order) { const p = R[n].parent, pq = p && D[p] ? tq.copy(D[p]).multiply(R[p].q) : tq.copy(p ? R[p].q : I_); J.b[n].quaternion.copy(pq.invert()).multiply(D[n]).multiply(R[n].q); } J.b.hips.position.copy(P.hips).sub(P.root).applyQuaternion(tq.copy(R.root.q).invert()); }
  // which way each finger rolls up: about the line across her knuckles
  const CURL = {}, FIST = {}; for (const [n, s] of SIDES) { const k = V().copy(R['pinky1' + n].p).sub(R['index1' + n].p).normalize(), fd = V().copy(R['middle2' + n].p).sub(R['middle1' + n].p).normalize(), palm = V().crossVectors(k, fd).multiplyScalar(s).normalize(); FIST[n] = V().copy(R['middle1' + n].p).sub(R['hand' + n].p).addScaledVector(palm, .026).addScaledVector(fd, .012); for (const f of FING) CURL[f + n] = f === 'thumb' ? V().crossVectors(V().copy(R['thumb3' + n].p).sub(R['thumb1' + n].p).normalize(), V().copy(palm).multiplyScalar(.75).addScaledVector(k, .65).normalize()).normalize() : k.clone().multiplyScalar(s); }
  const V4 = Q(), X = V(), Y = V(), Z = V(), M = new THREE.Matrix4(), q1 = Q(), q2 = Q(), q3 = Q(), q4 = Q(), a1 = V(), a2 = V(), dir = V(), kn = V(), sd = V();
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
  function lend(n, T, k) { place('uarm' + n); a1.copy(T).sub(P['uarm' + n]); const far = a1.length() - ARM[n] * .985; if (far <= 0) return; a2.copy(P['uarm' + n]).sub(P['clav' + n]); const l = a2.length(); X.crossVectors(a2, a1); const across = X.length() / l; if (across < 1e-4) return; X.normalize(); D['clav' + n].premultiply(q1.setFromAxisAngle(X, Math.min(.55, far / across * a1.length() / l) * k)); place('uarm' + n); }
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
  const TAUT = .993, LEN = {}; for (const [n] of SIDES) LEN[n] = V().copy(R['shin' + n].p).sub(R['thigh' + n].p).length() + V().copy(R['foot' + n].p).sub(R['shin' + n].p).length();
  J.feet = FT_ => FT;
  const newLegs = () => ({ L: { a: V(), k: V(), f: Q(), t: Q() }, R: { a: V(), k: V(), f: Q(), t: Q() } }), LS = newLegs(), LA = newLegs(), LB = newLegs();
  function legs(p, z, o) { const hq = p.get('hips'), hp = V().copy(p.h).multiplyScalar(H).add(R.hips.p); for (const [n] of SIDES) { const l = o[n], t = V().copy(R['thigh' + n].p).sub(R.hips.p).applyQuaternion(hq).add(hp); q1.copy(hq).multiply(p.get('thigh' + n)); l.k.copy(R['shin' + n].p).sub(R['thigh' + n].p).applyQuaternion(q1).add(t); q1.multiply(p.get('shin' + n)); l.a.copy(R['foot' + n].p).sub(R['shin' + n].p).applyQuaternion(q1).add(l.k); l.k.addScaledVector(t, -.5).addScaledVector(l.a, -.5); l.f.copy(q1).multiply(p.get('foot' + n)); l.t.copy(p.get('toe' + n)); l.a.z *= z; } return o; }
  const mixLegs = (a, b, k) => { for (const [n] of SIDES) { const x = a[n], y = b[n]; x.a.lerp(y.a, k); x.k.lerp(y.k, k); x.f.slerp(y.f, k); x.t.slerp(y.t, k); } };
  // ---- feet. on the ground they stay where they are, whatever the rest of her does; in the air they go where the recording wants them.
  // standing, when she has turned or drifted away from them, one takes a step, then the other. it is the ball of the foot that stays
  const foot0 = () => ({ p: V(), t: V(), from: V(), yaw: 0, ty: 0, y0: 0, ox: 0, oz: 0, oy: 0, vx: 0, vz: 0, vy: 0, wx: 0, wz: 0, lx: 0, lz: 0, gx: 0, gz: 0, g: 0, gv: 0, s: -1, T: .3, h: .03, up: 0, tip: 0, on: 1, flat: 0 }), FT = { L: foot0(), R: foot0(), ok: false, x: 0, z: 0, calm: 0, walk: false, mx: 0, mz: 0 }, TOE = {}, fwd = V(), yawOf = q => { fwd.set(0, 0, 1).applyQuaternion(q); return Math.atan2(fwd.x, fwd.z); };
  const OFF = [['ox', 'vx'], ['oz', 'vz'], ['oy', 'vy']];
  for (const [n] of SIDES) TOE[n] = V().copy(R['toe' + n].p).sub(R['foot' + n].p);
  const turnOf = () => { const q = root.quaternion; return 2 * Math.atan2(q.y, q.w); }, begin = (f, up, yr = 0) => { f.s = 0; f.from.copy(f.p); { const k = up > .004 ? Math.min(1, 2.2 / Math.max(.01, Math.hypot(f.wx, f.wz))) : 0; f.gx = f.wx * k; f.gz = f.wz * k; } f.y0 = f.yaw; f.up = up; const d = Math.hypot(f.t.x - f.p.x, f.t.z - f.p.z), dy = Math.abs(wrap(f.ty - f.yaw)); f.T = cl(.35 + d * .5 + dy * .10, .34, .60) / (1 + .30 * cl(Math.abs(yr) - .6, 0, 1.6)); f.h = Math.max(.012 + cl(d * .22 + dy * .04, 0, .07) - up * .7, 0); };
  const under = (x, z) => { const y = root.position.y, g = level()?.ground?.(x, z); return g == null || Math.abs(g - y) > .24 ? y : g; };
  function plant(dt, on, walk, yr) {
    const rx = root.position.x, rz = root.position.z, ry = turnOf(), c = Math.cos(ry), s = Math.sin(ry), far = !FT.ok || Math.hypot(rx - FT.x, rz - FT.z) > .5; FT.x = rx; FT.z = rz; FT.ok = true; FT.mx = FT.mz = 0;
    for (const [n, sg] of SIDES) { const f = FT[n], l = LS[n]; tv.copy(TOE[n]).applyQuaternion(l.f).add(l.a); f.hy = tv.y - R['toe' + n].p.y; f.t.set(rx + tv.x * c + tv.z * s, 0, rz - tv.x * s + tv.z * c); f.ty = ry + yawOf(l.f); if (far) { f.p.copy(f.t); f.yaw = f.ty; f.s = -1; f.ox = f.oz = f.oy = 0; f.lx = f.p.x; f.lz = f.p.z; f.g = under(f.p.x, f.p.z); f.gv = 0; } if (FT.walk && !walk && !f.on) begin(f, Math.max(0, f.hy)); f.on = on[sg > 0 ? 0 : 1]; }
    FT.walk = walk; FT.calm = Math.abs(yr) < .1 ? FT.calm + dt : 0; let best = null, most = 1; const air = Math.exp(-14 * dt);
    for (const [n] of SIDES) {
      const f = FT[n]; if (walk) f.s = -1; if (f.s >= 0) continue; if (!f.on) { for (const [o, v] of OFF) { const j = f[v] + 14 * f[o]; f[o] = (f[o] + j * dt) * air; f[v] = (f[v] - 14 * j * dt) * air; } f.p.x = f.t.x + f.ox; f.p.z = f.t.z + f.oz; f.yaw = f.ty + f.oy; continue; } f.vx = f.vz = f.vy = 0;
      let dx = f.p.x - f.t.x, dz = f.p.z - f.t.z, d = Math.hypot(dx, dz), dy = wrap(f.yaw - f.ty); if (walk) { if (d > .16) { f.p.x = f.t.x + dx * .16 / d; f.p.z = f.t.z + dz * .16 / d; } if (Math.abs(dy) > .55) f.yaw = f.ty + Math.sign(dy) * .55; continue; }
      const e = Math.max(d / .085, Math.abs(dy) / .50, FT.calm > 1.1 ? Math.max(d / .06, Math.abs(dy) / .24) : 0); if (e > most) { most = e; best = f; }
    }
    if (best && !(FT.L.s >= 0 && FT.L.s < .72) && !(FT.R.s >= 0 && FT.R.s < .72)) begin(best, 0, yr);
    for (const [n] of SIDES) {
      const f = FT[n], l = LS[n]; let lift = 0, tip = 0; if (f.s >= 0) { f.s += dt / f.T; const u = cl(f.s), e = ss(f.up ? 0 : .08, .96, u), lead = yr * f.T * (1 - u) * .5; f.p.lerpVectors(f.from, f.t, e); { const g = u * (1 - u) * (1 - u) * f.T; f.p.x += f.gx * g; f.p.z += f.gz * g; } f.yaw = f.y0 + wrap(f.ty + lead - f.y0) * e; lift = Math.pow(Math.sin(Math.PI * Math.pow(u, .85)), 1.7) * f.h + f.up * (1 - ss(0, .8, u)) - f.hy; tip = Math.pow(Math.sin(Math.PI * cl(u * 1.5)), 2) * .34 * cl(f.h / .05) - Math.pow(Math.sin(Math.PI * cl((u - .6) / .4)), 2) * .10; if (f.s >= 1) { f.s = -1; f.yaw = wrap(f.yaw); } }
      else { f.flat = damp(f.flat, walk || !f.on ? 0 : 1, 14, dt); lift = -f.hy * f.flat; } if (f.s >= 0) f.flat = 1;
      f.wx = (f.p.x - f.lx) / dt; f.wz = (f.p.z - f.lz) / dt; f.lx = f.p.x; f.lz = f.p.z; f.ox = f.p.x - f.t.x; f.oz = f.p.z - f.t.z; f.oy = wrap(f.yaw - f.ty); f.tip = tip; const ax = l.a.x, az = l.a.z; q2.setFromAxisAngle(UPY, f.oy); l.f.premultiply(q2); l.k.applyQuaternion(q2); if (tip) l.f.multiply(q3.setFromAxisAngle(X.set(1, 0, 0), tip)); tv.copy(TOE[n]).applyQuaternion(l.f); { const up = f.s >= 0 || !f.on, w = up ? cl(Math.hypot(f.wx, f.wz) * .12, 0, .2) / (Math.hypot(f.wx, f.wz) || 1) : 0, g = Math.max(under(f.p.x, f.p.z), up ? under(f.p.x + f.wx * w, f.p.z + f.wz * w) : -9), j = f.gv + 24 * (f.g - g), k = Math.exp(-24 * dt); f.g = g + (f.g - g + j * dt) * k; f.gv = (f.gv - 24 * j * dt) * k; l.a.y += f.g - root.position.y; } const x = f.p.x - rx, z = f.p.z - rz; l.a.x = x * c - z * s - tv.x; l.a.z = x * s + z * c - tv.z; l.a.y += lift + (tip ? Math.max(0, tip) * .09 : 0); FT.mx += (l.a.x - ax) / 2; FT.mz += (l.a.z - az) / 2;
    }
  }
  // a leg that is not long enough: first the heel comes up, and the ball of the foot stays where it is
  // walking, it starts to a little before that
  function heel(n, up, WK = 0) {
    const f = FT[n], l = LS[n], q = P['thigh' + n], L = LEN[n] * TAUT, far = (x, y, z) => Math.hypot(x - q.x, y + up - q.y, z - q.z); const a = .034 * Math.max(cl(WK * 1.5), f.s >= 0 ? ss(0, .25, f.s) * (1 - ss(.75, 1, f.s)) : 0); let d0 = far(l.a.x, l.a.y, l.a.z); const G = a > .001 ? give(d0, L, a) : L; if (d0 <= G + 1e-6) return;
    const T = a1.copy(TOE[n]).applyQuaternion(l.f).add(l.a), most = Math.min(.85, 1.15 + Math.asin(cl(fwd.set(0, 0, 1).applyQuaternion(l.f).y, -1, 1))); let th = 0;
    while (th < most) { const u = th + .07; a2.copy(TOE[n]).applyQuaternion(q1.copy(l.f).multiply(q2.setFromAxisAngle(X.set(1, 0, 0), u))); const d = far(T.x - a2.x, T.y - a2.y, T.z - a2.z); if (d <= G) { th += .07 * (d0 - G) / (d0 - d); break; } if (d >= d0) break; th = u; d0 = d; }
    if (th <= 0) return; l.f.multiply(q2.setFromAxisAngle(X.set(1, 0, 0), th)); l.a.copy(T).sub(a2.copy(TOE[n]).applyQuaternion(l.f)); f.heel += th;
  }
  // whatever else her feet were doing: that is where they are now
  const keep = () => { const ry = turnOf(), c = Math.cos(ry), s = Math.sin(ry), rx = root.position.x, rz = root.position.z; for (const [n] of SIDES) { const f = FT[n], v = P['toe' + n]; f.p.set(rx + v.x * c + v.z * s, 0, rz - v.x * s + v.z * c); f.yaw = ry + yawOf(D['foot' + n]); f.s = -1; f.on = 1; f.ox = f.oz = f.oy = f.wx = f.wz = 0; f.lx = f.p.x; f.lz = f.p.z; f.g = under(f.p.x, f.p.z); f.gv = 0; } FT.ok = true; FT.x = rx; FT.z = rz; FT.walk = false; };
  const sm = J.sm = { lean: 0, roll: 0, gz: 0, gx: 0, sit: 0, armR: 0, armL: 0, hair: V(), idle: 0, drop: 0, fx: 0, fz: 0, look: 0, cy: 0, cx: 0 }, sets = SETS[who] || SETS.josie, mover = J.mover = new Mover(sets), gA = makePose(), gB = makePose(), gC = makePose(), SEX = /zach|dell/.test(who) ? 'm_' : 'f_', eu = new THREE.Euler(), grip = new THREE.Vector2(.55, .55), held = { L: 0, R: 0 };
  let GAIT = GAITS[who] || GAITS.josie; J.gaits = (...a) => { GAIT = a; }; act.onGesture = (n, o) => speak.cue(J, mover, n, o); J.hang = (o, bone, p, q = Q()) => { const b = R[bone].q.clone().invert(); o.quaternion.copy(b).multiply(q); o.position.copy(p); if (bone === 'chest') o.position.add(HEART); o.position.applyQuaternion(b); J.b[bone].add(o); return o; }; J.front = p => V().copy(p).add(HEART).applyQuaternion(D.chest).add(P.chest);
  const clipOn = [1, 1], spring = (k, to, f, dt) => { const o = k + '_v', x = k + '_x'; sm[x] ??= to; const d = sm[x] - to, v = sm[o] || 0, j = v + f * d, e = Math.exp(-f * dt); sm[x] = to + (d + j * dt) * e; sm[o] = (v - f * j * dt) * e; if (Math.abs(to - sm[x]) < 5e-4 && Math.abs(sm[o]) < .005) { sm[x] = to; sm[o] = 0; } return sm[x]; };
  // towards something, without a jolt at the start or at the end
  const ease = (k, to, f, dt) => { const v = sm[k + '_v'] || 0, d = (sm[k] || 0) - to, j = v + f * d, e = Math.exp(-f * dt); sm[k] = to + (d + j * dt) * e; sm[k + '_v'] = (v - f * j * dt) * e; if (Math.abs(sm[k] - to) < 8e-4 && Math.abs(sm[k + '_v']) < .01) { sm[k] = to; sm[k + '_v'] = 0; } return sm[k]; };
  const bk = (q, rel) => D[q].multiply(rel);
  // the whole body for this moment, except the eyes and the face
  const seen = V(1e6, 0, 0);
  return { FIST, FT, place, commit, sm, twist, update(dt, st) {
    FT.seen = seen.distanceTo(root.position) < .5; seen.copy(root.position);
    J.t += dt; const t = J.t, v = st.speed, ac = st.accel || 0, go = J.going = v > .12 && (J.going ? v > .85 || ac > -.8 : ac > .3 || (v > .3 && ac > -.2)), W_ = J.w = spring('w', go ? 1 : 0, go ? 15 : 12, dt), sit = ease('sit', st.sit || 0, 7.5, dt), run = J.run = damp(J.run || 0, ss(2.0, 3.0, v), 7, dt); sm.idle = v > .1 || st.busy ? 0 : sm.idle + dt;
    const cr = st.crouch || 0, air = st.air || 0, sill = st.sill || 0, ride = st.ride, SA = st.stunt, sk = SA ? SA.k : 0;
    // ---- how fast she goes says how she goes: strolling, walking, hurrying, running, and everything between
    const vg = v < .05 && W_ < .02 ? (sm.vg_x = v, sm.vg_v = 0, v) : spring('vg', v, 11, dt), vv = Math.max(vg, .35); let i = 0; while (i < GAIT.length - 2 && vv > pace(GAIT[i + 1]) * H) i++; const g0 = GAIT[i], g1 = GAIT[i + 1] || g0, v0 = pace(g0) * H, v1 = pace(g1) * H, k01 = g0 === g1 ? 0 : cl((vv - v0) / (v1 - v0)), S0 = stride(g0) * H, S1 = stride(g1) * H; const S = mix(S0, S1, k01) * (vv < v0 ? Math.sqrt(vv / v0) : vv > v1 ? Math.pow(vv / v1, .45) : 1); J.stride = S; J.prev = J.phase; if (go && W_ < .25 && !(J.was > .12)) { J.phase = setOff(g0, S / S0); J.prev = J.phase; } J.was = v; J.phase = (J.phase + (v > .05 ? v / S : 0) * dt) % 1; const ph = J.phase;
    // ---- what the recorded people do
    speak.step(J, mover, act, dt, st); mover.be(st.sit ? 'sit' : ride || sk > .5 || cr > .5 || sill > .5 ? 'calm' : J.way || 'stand'); const p = mover.step(dt); if (cr > .001) blend(p, sample(SEX + 'crouch', mix(.15, 1.8, cr), gC), ss(0, .2, cr)); if (sit > .001) p.h.multiplyScalar(1 - sit); const WK = sm.wk = ride || W_ < .003 ? 0 : W_ * (1 - sit) * (1 - air), SW = (1 - WK) * (1 - sit) * (ride ? 0 : 1) * (1 - sk) * (1 - air); legs(p, 1, LS); clipOn[0] = p.on[0]; clipOn[1] = p.on[1];
    if (WK > 0) { gait(g0, ph, gA); legs(gA, S / S0, LA); if (k01 > .001) { gait(g1, ph, gB); legs(gB, S / S1, LB); blend(gA, gB, k01); mixLegs(LA, LB, k01); } const wl = 1 - .85 * (mover.wL || 0), wr = 1 - .85 * (mover.wR || 0); blend(p, gA, [WK, WK * (1 - .3 * mover.gw), WK * wl, WK * wr, WK]); }
    // ---- hips
    sm.lean = damp(sm.lean, cl(st.accel || 0, -3, 3) * .016 + .02 * run * W_, 7, dt); sm.roll = damp(sm.roll, cl(-st.yawRate * v * .035, -.14, .14), 6, dt); D.root.identity(); P.root.copy(R.root.p); hip.copy(p.h).multiplyScalar(H); D.hips.copy(p.get('hips')).premultiply(E(sm.lean, 0, sm.roll * .6));
    if (WK > 0) mixLegs(LS, LA, WK);
    if (SW + WK > .02) plant(dt, go && WK > 0 ? gA.on : clipOn, go && WK > 0, st.yawRate || 0); else FT.ok = false;
    // standing, her weight goes where her feet are
    sm.fx = damp(sm.fx, cl(FT.mx, -.12, .12) * .8 + (FT.L.s >= 0 ? -.022 : FT.R.s >= 0 ? .022 : 0), 6, dt); sm.fz = damp(sm.fz, cl(FT.mz, -.12, .12) * .8, 6, dt); hip.x += sm.fx * SW; hip.z += sm.fz * SW;
    if (st.swingV && sit) D.hips.premultiply(E(-.12 * st.swingV * sit, 0, 0)); if (sill) { hip.z -= .06 * sill; bk('hips', E(.20 * sill, 0, 0)); }
    if (ride) { const h = ride.stand || 0; hip.set(Math.sin(ride.crank) * .012 * ride.pedal, .945 + .10 * h, -.265 + .22 * h).sub(R.hips.p); D.hips.copy(E(.26 + .06 * h, 0, Math.sin(ride.crank) * .03 * ride.pedal)); }
    if (SA) { hip.lerp(tv.copy(SA.hip).sub(R.hips.p), sk); D.hips.slerp(SA.hr, sk); } place('hips');
    // no leg is longer than it is: if a foot is too far off, she comes down to it
    FT.L.heel = FT.R.heel = 0; if (SW + WK > .02 && !ride) { let dn = 0; for (const [n] of SIDES) { place('thigh' + n); heel(n, (n === 'L' ? st.stepL : st.stepR) || 0, WK); const a = LS[n].a, q = P['thigh' + n], dx = a.x - q.x, dz = a.z - q.z, up = a.y + ((n === 'L' ? st.stepL : st.stepR) || 0), L = Math.min(LEN[n] * TAUT, give(Math.hypot(dx, dz, q.y - up), LEN[n], .022)), y = up + Math.sqrt(Math.max(.01, L * L - dx * dx - dz * dz)); dn = Math.max(dn, q.y - y); } dn = Math.min(dn, mix(.2, .014, cl(WK * 2))); sm.drop = damp(sm.drop, dn, dn > sm.drop ? 26 : 7, dt); hip.y -= Math.max(sm.drop, dn - .014) * (1 - sit) * (1 - sk) * (1 - air);
      // coming to a stop her knees give, and take it
      const soft = !go || ac < -2; if (sm.hy == null || Math.abs(sm.hy - hip.y) > .25 || sit > .02 || sk > .02 || air > .02) { sm.hy = hip.y; sm.hv = sm.ho = 0; } else if (soft) { const f = 26, d = sm.hy - hip.y, j = sm.hv + f * d, e = Math.exp(-f * dt); sm.hy = hip.y + (d + j * dt) * e; sm.hv = (sm.hv - f * j * dt) * e; sm.ho = sm.hy - hip.y; } else { sm.ho = (sm.ho || 0) * Math.exp(-14 * dt); sm.hv = (hip.y + sm.ho - sm.hy) / dt; sm.hy = hip.y + sm.ho; }
      hip.y = sm.hy; place('hips'); for (const [n] of SIDES) { place('thigh' + n); heel(n, (n === 'L' ? st.stepL : st.stepR) || 0, WK); } } else sm.hy = null;
    // ---- back
    const br = act.breath, ln = act.lean, rs = q3.copy(p.get('spine')).multiply(E(ln * .5 + .006 * br + fit.back[0], 0, sm.roll * .3)); D.spine.copy(D.hips).multiply(rs); D.mid.copy(D.spine).multiply(p.get('mid')).multiply(E(ln * .5 + .004 * br + fit.back[1], 0, 0)); D.chest.copy(D.mid).multiply(p.get('chest')).multiply(E(ln * .3 - .020 * br + fit.back[2], 0, 0));
    if (sill) { const q = E(.09 * sill, 0, 0); D.spine.copy(D.hips).multiply(p.get('spine')).multiply(q); D.mid.copy(D.spine).multiply(p.get('mid')).multiply(q); D.chest.copy(D.mid).multiply(p.get('chest')).multiply(q); }
    if (ride) { D.spine.copy(E(.36, 0, 0)).multiply(q3.identity().slerp(p.get('spine'), .4)); D.chest.copy(E(.40 + .010 * br, -ride.steer * .12, 0)).multiply(q3.identity().slerp(p.get('chest'), .4)); D.mid.copy(D.spine).slerp(D.chest, .5); }
    if (SA) { const q0 = D.spine.clone(), q9 = D.mid.clone(), c0 = D.chest.clone(), half = q3.identity().slerp(SA.ch, .5); D.spine.copy(D.hips).multiply(SA.sp).multiply(E(.012 * br, 0, 0)); D.mid.copy(D.spine).multiply(half); D.chest.copy(D.mid).multiply(half).multiply(E(-.018 * br, 0, 0)); D.spine.copy(q0.slerp(D.spine, sk)); D.mid.copy(q9.slerp(D.mid, sk)); D.chest.copy(c0.slerp(D.chest, sk)); }
    // ---- where she is looking: the eyes go first, the head comes after, and the shoulders a little, if it is far
    let gy = 0, gx = 0, far = 9, has = !!st.look; for (const n of ['spine', 'mid', 'chest', 'neck']) place(n); D.neck.copy(D.chest).multiply(p.get('neck')); place('head'); D.head.copy(D.neck).multiply(p.get('head'));
    if (has) { tv.copy(st.look); root.worldToLocal(tv).sub(X.set(0, P.head.y + .04, P.head.z + .06)); far = tv.length(); gy = Math.atan2(tv.x, tv.z); gx = -Math.atan2(tv.y, Math.hypot(tv.x, tv.z)); if (Math.abs(gy) > 2.1) has = false; gy = cl(gy, -1.35, 1.35); gx = cl(gx, -.65, .6); } sm.look = damp(sm.look, has ? 1 : 0, 3.5, dt); const lk = sm.look;
    eu.setFromQuaternion(D.head, 'YXZ'); const cy = eu.y, cx = eu.x, cz = eu.z; sm.cy = damp(sm.cy, cy, 1.1, dt); sm.cx = damp(sm.cx, cx, 1.1, dt); if (!has) { gy = cl(cy, -1.2, 1.2) + cl(st.yawRate * .16, -.45, .45); gx = cx; } else gy += cl(st.yawRate * .10, -.3, .3); if (ride) gx = cl(gx - .06, -.6, .3);
    const jump = has ? Math.abs(gy - (sm.ogy ?? gy)) + Math.abs(gx - (sm.ogx ?? gx)) : 0; if (jump > .28) { if (Math.random() < .8) act.blink(); sm.wait = .09 + Math.random() * .08; } sm.ogy = gy; sm.ogx = gx; sm.wait = (sm.wait || 0) - dt; const part = has ? .60 + .30 * ss(.12, .8, Math.abs(gy)) : 1, hy = gy * part, hx = has ? gx * (.55 + .25 * ss(.1, .5, Math.abs(gx))) : gx;
    for (const [k, w, f] of [['gz', hy, 6.2], ['gx', hx, 6.2]]) { const g = sm.wait > 0 ? sm['h' + k] ?? sm[k] : w; sm['h' + k] = g; sm['v' + k] = (sm['v' + k] || 0) + ((g - sm[k]) * f * f - (sm['v' + k] || 0) * 2 * f * .86) * dt; sm[k] += sm['v' + k] * dt; }
    const yaw = mix(cy, sm.gz + (cy - sm.cy) * .45, lk), pit = mix(cx, sm.gx + (cx - sm.cx) * .55, lk), tw_ = cl(yaw - cy, -1.1, 1.1) * (1 - sk) * (ride ? .3 : 1), far_ = Math.sign(tw_) * Math.max(0, Math.abs(tw_) - .22); if (Math.abs(far_) > .001) { q3.setFromAxisAngle(UPY, far_ * .10); D.spine.premultiply(q3); D.mid.premultiply(q3.setFromAxisAngle(UPY, far_ * .20)); D.chest.premultiply(q3.setFromAxisAngle(UPY, far_ * .30)); for (const n of ['mid', 'chest', 'neck']) place(n); D.neck.copy(D.chest).multiply(p.get('neck')); }
    const h = act.head, sv = act.shiver > .02 ? act.shiver * (Math.sin(t * 61) * .6 + Math.sin(t * 47) * .4) * (.5 + .5 * Math.sin(t * 1.9)) : 0, calm = 1 - W_ * .5; q4.copy(D.neck).multiply(p.get('head')).invert(); D.head.copy(E(pit + h[0] + (SA ? SA.hd[0] * sk : 0) + act.nod * .16 - br * .010 + (act.gig || 0) * -.05 + sv * .006 + .010 * sn(t * .47, 2.2) * calm, yaw + h[1] + (SA ? SA.hd[1] * sk : 0) + (act.shake || 0) + sv * .010, cz * mix(1, .7, lk) + sm.roll * .3 + h[2] + (SA ? SA.hd[2] * sk : 0) + act.tilt + sm.gz * .06 * lk));
    q4.premultiply(D.head); D.neck.premultiply(q3.identity().slerp(q4, .42)); place('head');
    // ---- shoulders
    const up0 = (act.sh || 0) * .34 + br * .020 + fit.sh; for (const [n, s] of SIDES) { place('clav' + n); const c = q3.copy(D.chest).multiply(p.get('clav' + n)); D['uarm' + n].copy(c).multiply(p.get('uarm' + n)); D['clav' + n].copy(c).multiply(E(0, -s * .10 * Math.max(0, act.sh), s * cl(up0 + (st['shrug' + n] || 0), -.25, .7)));
      if (SA && SA['h' + n].on * sk > .001) lend(n, SA['h' + n].p, SA['h' + n].on * sk); }
    // ---- legs
    for (const [n, s] of SIDES) {
      place('thigh' + n); const l = LS[n], A = l.a, fq = l.f, f0 = R['foot' + n].p, pole = l.k.addScaledVector(fwd.set(s * .05, 0, 1).applyQuaternion(q3.identity().slerp(fq, .3)), .02); let toe = (FT[n].tip > 0 ? -FT[n].tip * .8 * SW : 0) - (FT[n].heel || 0) * .95; A.y += (n === 'L' ? st.stepL : st.stepR) || 0; if (toe) l.t.multiply(E(toe, 0, 0)); pole.normalize();
      if (sit > .001) { const sv = st.swingV || 0, B = V(s * (st.wide || .10), P.hips.y - (st.drop || .42) - .05 * sv + .06 * Math.max(0, sv), (st.fore || .30) + .16 * sv + (s > 0 ? .03 : 0)); A.lerp(B, sit); fq.slerp(E(st.drop ? 0 : .25 - .35 * sv, s * .10, 0), sit); l.t.slerp(I_, sit); pole.lerp(V(s * (st.drop ? .30 : .12), .9, .8), sit); }
      if (air) { A.lerp(tv.set(s * .10, P.hips.y - .70 * HK - .05 * s, .05 + .10 * s), air); fq.slerp(E(.55, s * .1, 0), air); }
      if (ride) { const a = ride.crank + (s > 0 ? 0 : Math.PI), py = .30 + .155 * Math.sin(a), pz = -.08 + .155 * Math.cos(a), tilt = .16 - .20 * Math.cos(a + .5); fq.copy(E(tilt, s * .04, 0)); A.set(s * .115, py + .018, pz + .02).sub(tv.copy(TOE[n]).applyQuaternion(fq)); if (ride.down && s > 0) A.lerp(tv.set(.30, f0.y, .02), ride.down); pole.set(s * .10, .3, 1); l.t.identity(); }
      if (SA) { const f = SA[n]; A.lerp(f.p, sk); fq.slerp(f.q, sk); pole.lerp(f.pole, sk); l.t.slerp(E(-f.toe, 0, 0), sk); }
      reach('thigh' + n, 'shin' + n, 'foot' + n, A, pole, ride ? .07 : 0); swivel('thigh' + n, 'shin' + n, 'foot' + n, dt, !FT.seen); D['foot' + n].copy(fq); place('toe' + n); D['toe' + n].copy(fq).multiply(l.t);
    }
    { const off = sit + sk + air, away = off < (sm.off || 0); sm.off = off; if (SW + WK < .02 || (SW + WK < .5 && away)) { for (const [n] of SIDES) place('toe' + n); keep(); } }
    // ---- arms
    const hold = st.hold, aR = ease('armR', hold === 'walkie' ? 1 : 0, 9.5, dt), strap = ease('armL', hold === 'strap' ? 1 : 0, 6.5, dt); held.L = Math.max(strap, sit, ride ? 1 : 0, sill); held.R = Math.max(aR, sit, ride ? 1 : 0, sill);
    for (const [n, s] of SIDES) {
      place('uarm' + n); D['farm' + n].copy(D['uarm' + n]).multiply(p.get('farm' + n));
      // a coat is thicker than what they wore: an arm that hangs hangs a little further out
      { tv.copy(AX['uarm' + n]).applyQuaternion(D['uarm' + n]).applyQuaternion(q1.copy(D.chest).invert()); const dn = ss(.55, .95, -tv.y) * (1 - .6 * ss(.10, .35, Math.abs(tv.z))); if (dn > .001) { q3.copy(D.chest).multiply(E(0, 0, s * fit.out * dn)).multiply(q1); D['uarm' + n].premultiply(q3); D['farm' + n].premultiply(q3); } }
      place('farm' + n); place('hand' + n); D['hand' + n].copy(D['farm' + n]).multiply(p.get('hand' + n)); const go = n === 'R' ? aR : strap; if (go > .001) {
        if (n === 'R') { const hq = D.head.clone().slerp(D.chest, .35), hand = hq.clone().multiply(E(0, .95, 0)).multiply(E(-1.45, 0, 0)), T = V(-.062, -.024, .150).applyQuaternion(hq).add(P.head).sub(V().copy(RADIO).applyQuaternion(hand)); to('R', go, hand, T, V(-.55, -.85, .1)); }      // the radio goes to her mouth, and her hand goes where the radio is
        else { const hand = D.chest.clone().multiply(HOLD), T = V(...(fit.strap || [.108, .100, .138])).applyQuaternion(D.chest).add(P.chest).sub(V().copy(FIST.L).applyQuaternion(hand)); to('L', go, hand, T, V(.75, -.75, -.35)); } }
      if (sit > .001 && !(n === 'R' && aR > .5) && !st.free) { const hand = st.edge ? FLAT(s) : E(-1.86, s * -.18, 0), T = st.edge ? V(s * .235, P.hips.y - .045, -.01) : V(s * .23, P.hips.y + .36, .055).sub(V().copy(FIST[n]).applyQuaternion(hand)); to(n, sit, hand, T, V(s * .45, st.edge ? .1 : -.85, st.edge ? -.9 : -.55)); }
      if (sill) to(n, sill, E(0, s * -.75, 0).multiply(FLAT(s)), V(s * .185, (st.sillY || .6) + .02, (st.sillZ || .27) + .02), V(s * .9, -.35, -.35));
      if (air) to(n, air * .7, E(-.7, 0, s * .3), V(s * .46, P.chest.y - .165, .18), V(s * .8, -.6, -.4));
      if (ride) { const c = Math.cos(ride.steer), sn_ = Math.sin(ride.steer), hx = s * .305, hz = -.265, hand = E(0, ride.steer, 0).multiply(E(-1.12, 0, 0)).multiply(E(0, s * -1.15, 0)); to(n, n === 'R' ? 1 - aR : 1, hand, V(hx * c + hz * sn_, .996, .33 - hx * sn_ + hz * c).sub(V().copy(FIST[n]).applyQuaternion(hand)), V(s * .8, -.75, -.25)); }
      const h = st.hands?.[n], K = 'h' + n; if (h) sm['T' + n] = h; ease(K, h ? 1 : 0, (h?.k || 6) * 1.6, dt); const g = sm['T' + n]; if (!(sm[K] > .002 && g)) { if (HO[n]) HO[n].w = 0; } else { const T = V(...g.p), hq = g.q.clone(); if (g.of) { if (g.of === 'chest') T.add(HEART); T.applyQuaternion(D[g.of]).add(P[g.of]); hq.premultiply(D[g.of]); } follow(n, T, hq, sm[K], dt); to(n, sm[K], hq, T, V(...(g.pole || [s * .7, -.8, -.3]))); held[n] = Math.max(held[n], sm[K]); }
      if (SA) { const g = SA['h' + n], k = sk * g.w; held[n] = Math.max(held[n] * (1 - sk), k); if (k > .002) { const at = g.kn > .001 ? V(s * .010, .080, -.050).add(P['shin' + n]).multiplyScalar(g.kn).add(g.p) : g.p; to(n, k, a => { const fr = V4.copy(a).multiply(E(-.12, 0, 0)), A = g.qa || fr, B = g.qb || fr; return A.clone().slerp(B, g.e); }, at, g.pole, g.on); } }
      swivel('uarm' + n, 'farm' + n, 'hand' + n, dt, !FT.seen);
    }
    // ---- fingers: as they were recorded, or round what they hold
    grip.set(2.9, mix(2.9, 2.1, aR)); if (sill || (st.edge && sit)) grip.setScalar(mix(grip.x, .25, Math.max(sill, sit))); if (ride) { grip.x = 2.5; grip.y = mix(2.5, 2.1, aR); } if (sm.hL > .01 && sm.TL?.grip != null) grip.x = mix(grip.x, sm.TL.grip, sm.hL); if (sm.hR > .01 && sm.TR?.grip != null) grip.y = mix(grip.y, sm.TR.grip, sm.hR); if (SA) { grip.x = mix(grip.x, SA.hL.grip, sk * SA.hL.w); grip.y = mix(grip.y, SA.hR.grip, sk * SA.hR.w); }
    for (const [n, s] of SIDES) { const g = s > 0 ? grip.x : grip.y, w = cl(held[n]); for (const f of FING) { let q = D['hand' + n]; const c = CURL[f + n], th = f === 'thumb'; for (let i = 1; i < 4; i++) { const b = f + i + n; q3.copy(q).multiply(p.get(b)); if (w > .001) q3.slerp(q4.copy(q).multiply(tq.setFromAxisAngle(c, g * (th ? [.22, .16, .20][i - 1] : [.36, .42, .24][i - 1] * (1 + (FING.indexOf(f) - 2) * .07)))), w); D[b].copy(q3); q = D[b]; place(b); } } }
    // ---- backpack and hair lag a little behind
    const c2 = Math.cos(ph * 4 * Math.PI - .5), c1 = Math.sin(ph * 2 * Math.PI + .35), vy = c2 * W_ * mix(.03, .10, run); place('pack'); D.pack.copy(D.chest).multiply(E(vy * .7 + .02 * (st.swingV || 0) * sit, 0, -sm.roll * .6 + c1 * -.03 * W_)); const wind = .02 + .03 * sn(t * .9, 2);
    sm.hair.x = damp(sm.hair.x, sm.lean * .9 + run * .22 * W_ - (st.swingV || 0) * .5 * sit + vy * .8, 6, dt); sm.hair.y = damp(sm.hair.y, cl(-st.yawRate * .10, -.3, .3), 5, dt); for (const [n, a] of [['hairL', 1], ['hairR', -1], ['hairB', 0]]) { place(n); D[n].copy(D.head).slerp(D.chest, .42).multiply(E(-sm.gx * .3 + sm.hair.x * (n === 'hairB' ? .9 : .5) + wind * .4, 0, sm.hair.y + a * .03 + wind * .6 + .04 * Math.sin(ph * 12.57 + a) * W_)); }
    for (const [n] of SIDES) { twist(D['clav' + n], D['uarm' + n], AX['uarm' + n], -.72, D['sho' + n]); twist(D['farm' + n], D['hand' + n], AX['farm' + n], .5, D['ftw' + n], D['farm' + n]); place('sho' + n); place('ftw' + n); }
    return { gy: has ? gy : yaw, gx: has ? gx : pit, far };
  } };
  // the first step: which moment of the walk is most like how the feet are standing now?
  function setOff(g, z) {
    if (!FT.ok) return .27; let best = 9, at = .27; const ry = turnOf(), c = Math.cos(ry), s = Math.sin(ry);
    for (let i = 0; i < 26; i++) { const ph = .10 + .40 * (i % 13) / 12 + (i > 12 ? .5 : 0); gait(g, ph, gC); legs(gC, z, LB); let e = 0; for (const [n] of SIDES) { const f = FT[n], x = f.p.x - root.position.x, y = f.p.z - root.position.z, on = gC.on[n === 'L' ? 0 : 1]; tv.copy(TOE[n]).applyQuaternion(LB[n].f).add(LB[n].a); e += Math.hypot(tv.x - x * c + y * s, 1.5 * (tv.z - x * s - y * c)) * (on ? 1 : .5) + (on ? 0 : .5 * Math.max(0, tv.y - R['toe' + n].p.y)); } if (e < best) { best = e; at = ph; } }
    return at;
  }
}
