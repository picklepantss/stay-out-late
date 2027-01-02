// Whole movements, done by real people and fitted to ours and to the place beforehand (art/moves/takes.py): who does which, where, and when.
import * as THREE from 'three';
import { lasts, stands, inHand } from './moves.js'; import { ground } from './world.js';
const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export function makeTakes(G) {
  const HERE = [0, 0, 0], { P, J } = G, its = X => X === J ? P.st : X.st;
  // she is somewhere in the middle of it: the root of her has to be there too, for when it is over
  const there = (X, K, t) => { const [x, z, a] = K.home ? HERE : stands(K.n, t), c = Math.cos(K.yaw), s = Math.sin(K.yaw), px = K.x + x * c + z * s, pz = K.z - x * s + z * c; if (X === J) { P.pos.x = px; P.pos.y = -pz; P.yaw = K.yaw + a; P.v = 0; P.auto = P.want = null; } else X.was = [px, K.h, pz, K.yaw + a]; };
  const start = (X, n, at, o) => its(X).take = { n, t: o.from || 0, x: at[0], z: -at[1], h: at[2] ?? ground(at[0], -at[1]), yaw: at[3] || 0, ease: o.ease, look: o.look, out: o.out, home: o.home, desk: o.desk };
  // a thing that somebody has in the hand (or on the head) goes where that goes. when it changes hands it does not jump
  const held = new Map(), m = new THREE.Matrix4(), p0 = V(), q0 = Q(), s0 = V(), p1 = V(), q1 = Q();
  G.carry = (it, X, bone, p, q, dt = 0, key = '', T = .3) => {
    const c = held.get(it) || held.set(it, { p: V(), q: Q(), t: 9 }).get(it), k = X.name + bone + key, moved = c.k !== k, b = X.b[bone]; let was = moved && c.k && it.parent && it.visible; if (was) { it.updateWorldMatrix(true, false); b.updateWorldMatrix(true, false); m.copy(b.matrixWorld).invert().multiply(it.matrixWorld).decompose(p0, q0, s0); }
    X.hang(it, bone, p, q); it.visible = true; if (moved) { c.k = k; c.t = 9; if (was && p0.distanceTo(it.position) < .3) { c.p.copy(p0).sub(it.position); c.q.copy(q0).multiply(q1.copy(it.quaternion).invert()); if (c.q.w < 0) c.q.set(-c.q.x, -c.q.y, -c.q.z, -c.q.w); c.t = 0; } }
    c.t += dt; const w = 1 - ss(c.t / T); if (w > 0) { it.position.addScaledVector(c.p, w); it.quaternion.premultiply(q1.identity().slerp(c.q, w)); }
  };
  G.letGo = it => { held.delete(it); it.removeFromParent(); };
  // o.it: what is in her right hand, from o.since to o.until
  const along = (X, K, o, dt) => { if (o.it && K.t >= (o.since ?? 0) && K.t < (o.until ?? 1e9) && inHand(K.n, K.t, p1, s0.q ||= Q())) G.carry(o.it, X, 'handR', p1, s0.q, dt, K.n); };
  // at: [x, y, height, yaw] of the place it was fitted to. o: from, to (seconds), sp: how fast, ease: how softly into it, out: how softly out of it, look: how much of where she looks is her own. f(t, K) every moment
  G.play = (X, n, at, o = {}, f = () => { }) => new Promise(ok => {
    const K = start(X, n, at, o), to = o.to ?? lasts(n); along(X, K, o, 0); f(K.t, K);
    const h = dt => { if (its(X).take !== K) { G.tasks.delete(h); return ok(); } K.t = Math.min(to, K.t + dt * (o.sp || 1)); there(X, K, K.t); along(X, K, o, dt); f(K.t, K, dt); if (K.t >= to - 1e-3) { G.tasks.delete(h); if (o.free) G.free(X); ok(); } }; G.tasks.add(h);
  });
  // the same, round and round, until something else begins
  G.stay = (X, n, at, o = {}, f = () => { }) => { const K = start(X, n, at, o), T = lasts(n); let q = 0; along(X, K, o, 0); f(0, K); const h = dt => { if (its(X).take !== K) return G.tasks.delete(h); q += dt; K.t = (K.t + dt * (o.sp || 1)) % T; along(X, K, o, dt); f(q, K, dt); }; G.tasks.add(h); };
  // and then she is on her own again
  G.free = X => { const s = its(X), K = s.take; if (!K) return; there(X, K, K.t); s.take = null; if (X !== J) { const [x, y, z, a] = X.was; X.root.position.set(x, y, z); X.root.rotation.set(0, a, 0); } };
}
