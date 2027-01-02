// Somebody walks beside a bicycle. It goes where its wheels point and never sideways. She walks on its left, one hand on the bar, the other on the saddle; what the bicycle runs into, she runs into, too.
import * as THREE from 'three';
import { ground, level, climbing } from './world.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const V = (...a) => new THREE.Vector3(...a), E = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
const SIDE = .43, BACK = -.20, AXLE = .33;        // where she walks: that far to its left, that far behind its middle. and it turns about a place that far behind its middle
// what of it needs room, and how much: [how far to the front, how far to the left, how thick]. the last one is she
const PARTS = [[.70, 0, .12], [.10, 0, .33], [-.68, 0, .12], [BACK, SIDE, .25]];
const AX = V(0, .979, -.204).normalize(), HEAD = V(0, .64, .355), GRIP = V(.305, .992, .068), SEAT = V(-.01, .925, -.325);        // the axis the bar turns on, and where hands go
export function makeWheel(G) {
  const { P, J, I, S } = G, w = G.wheel = { on: false, x: 0, y: 0, yaw: 0, v: 0, va: 0, yr: 0, steer: 0, lean: 0, roll: 0, crank: -.6, tk: 0, tilt: 0, h: 0, step: 0, hands: null, heard: null, to: null }, B = () => G.bike, o = { x: 0, y: 0 };
  const at = (f, l) => { const s = Math.sin(w.yaw), c = Math.cos(w.yaw); return [w.x + s * f + c * l, w.y - c * f + s * l]; }; w.at = at;
  // ---- its own two wheels, on whatever they stand on
  function pose(dt, fresh) {
    const so = level().solid, g = f => { const [x, y] = at(f, 0), h = ground(x, -y); return so && Math.abs(x) < 90 ? so.lies(x, y, h) : h; }, a = g(.52), b = g(-.50), k = fresh ? 1e3 : 22; const was = w.fh ?? a; w.fh = a; if (!fresh && w.v > .1 && a - was > .022) w.bump?.(a - was, w.v);
    w.h = damp(w.h, (a + b) / 2, k, dt); w.tilt = damp(w.tilt, -Math.atan2(a - b, 1.02), k, dt); const r = B().root; r.position.set(w.x, w.h + .012, -w.y); r.rotation.set(w.tilt, w.yaw, w.lean, 'YXZ'); B().pose(w.roll, w.crank, w.steer);
  }
  // ---- her hands on it. everything is said as seen from her, because that is how her arms think
  const q = new THREE.Quaternion(), iq = new THREE.Quaternion(), bq = new THREE.Quaternion(), p = V(), eu = new THREE.Euler();
  const mine = (n, loc, hand, pole, grip, k) => { const h = P.st.hands?.[n]?.wheel ? P.st.hands[n] : { wheel: 1, p: [0, 0, 0], q: new THREE.Quaternion() }; iq.setFromEuler(eu.set(0, P.yaw, 0, 'YXZ')).invert(); bq.setFromEuler(eu.set(w.tilt, w.yaw, w.lean, 'YXZ')); p.copy(loc).applyQuaternion(bq); p.x += w.x - P.pos.x; p.y += w.h + .012 - P.y; p.z += -w.y + P.pos.y; p.applyQuaternion(iq); h.q.copy(iq).multiply(bq).multiply(hand); h.p = p.toArray(); h.pole = pole; h.grip = grip; h.k = k; return h; };
  const barL = () => { q.setFromAxisAngle(AX, w.steer); const hand = q.clone().multiply(E(0, w.gy ?? -.35, 0)).multiply(E(w.gx ?? -1.12, 0, 0)).multiply(E(0, w.gz ?? -1.15, 0)); const loc = V().copy(GRIP).sub(HEAD).applyQuaternion(q).add(HEAD).sub(V().copy(J.FIST.L).applyQuaternion(hand)); return mine('L', loc, hand, [.75, -.55, -.75], 2.4, 2.4); };
  const seat = () => { const f = w.sf || [-.86, -.16, .48], hand = J.palm('R', f, w.sp || [.05, -1, -.02]), loc = V().copy(SEAT).addScaledVector(V(...f).normalize(), -.085).add(V(0, .035, 0)); return mine('R', loc, hand, [-.55, -.35, -.9], .75, 2.2); };
  function hands() { const h = w.hands; if (!h) return; P.st.hands = { ...(h.L ? { L: h.L === 1 ? barL() : h.L() } : {}), ...(h.R ? { R: h.R === 1 ? seat() : h.R() } : {}) }; }
  // she changes her place beside it on her own feet: no faster than a step, and no faster all at once
  const near_ = (k, to, start, dt) => { const x = w[k] ?? start, v = w[k + 'v'] = damp(w[k + 'v'] || 0, cl((to - x) * 6, -.72, .72), 13, dt); w[k] = x + v * dt; };
  // ---- and where it all goes
  function go(dt) {
    const so = level().solid, L = so?.now(false) || [], m = P.locked || w.to ? { x: 0, y: 0, mag: 0 } : I.move; let want = 0, turn = 0, back = false, left = null;
    if (w.to) { const t = w.to, dx = t.x - w.x, dy = t.y - w.y, s = Math.sin(w.yaw), c = Math.cos(w.yaw), f = dx * s - dy * c, l = dx * c + dy * s, d = Math.hypot(dx, dy); t.t -= dt; if (t.t < 0 || (Math.abs(f) < .03 && Math.abs(wrap(t.yaw - w.yaw)) < .03 && Math.abs(w.v) < .08)) { w.to = null; t.done?.(); } else { want = cl(f * 1.8, -.4, t.v || .8); if (f >= 0 && f < .34) left = f; turn = wrap(t.yaw - w.yaw) + cl(l * 1.6, -.6, .6) * Math.sign(f || 1) * ss(.02, .25, d); if (Math.abs(f) < .05) turn = wrap(t.yaw - w.yaw); const q = cl(l * 1.6, -.22, .22), e = Math.abs(f) < .12 ? f * 1.5 : 0; w.slide = [c * q + s * e, s * q - c * e]; } }
    else if (m.mag > 0) {
      const s = Math.sin(P.cy), c = Math.cos(P.cy); let df = wrap(Math.atan2(s * m.y - c * m.x, c * m.y + s * m.x) - w.yaw); const a = Math.abs(df); back = w.back = a > (w.back ? 1.9 : 2.3) && m.y < -.4 && Math.abs(wrap(P.cy - w.yaw)) < 1.3;
      // right round, and it is all the same which way: she takes the side with room, and then sticks to it
      if (!back && a > 1.9) { if (!w.way) { const r = l => { const [x, y] = at(.5, l); return so ? so.room(x, y, o) : 1; }; const L_ = Math.min(r(1.1), r(1.8)), R_ = Math.min(r(-1.1), r(-1.8)); w.way = a < 2.5 ? Math.sign(df) : L_ > R_ - .05 ? 1 : -1; } if (Math.sign(df) !== w.way) df = (2 * Math.PI - a) * w.way; } else w.way = 0;
      if (back) { want = -.45; turn = -cl(wrap(df - Math.PI) * .8, -.3, .3); } else { if (w.round) { df += w.round; if ((w.rt -= dt) < 0) w.round = 0; } const sp = I.run ? 1.75 : I.mode === 'keys' ? .86 : .30 + .75 * m.mag; want = sp * (.42 + .58 * Math.max(0, Math.cos(df))); turn = df; }
    } else w.back = w.way = 0;
    // it is heavy: it gets going slowly, and it takes her a step to stop it
    { const k = want > w.v ? 3.6 : 5.5, d = w.v - want, j = w.va + k * d, e = Math.exp(-k * dt); w.v = want + (d + j * dt) * e; w.va = (w.va - k * j * dt) * e; if (!want && Math.abs(w.v) < .03) w.v = w.va = 0; }
    // round a bend to her side she has to have room to go on walking forwards
    const v = w.v, most = want || w.to ? turn > 0 ? Math.max(w.round > 0 ? .30 : 0, cl((v - .10) / SIDE, .0, 1.25)) : .45 + .55 * Math.abs(v) : 0; w.yr = damp(w.yr, back ? turn : cl(turn * 2.4, -most, most), 7, dt); const fx0 = w.x, fy0 = w.y, yaw0 = w.yaw, jx = P.pos.x, jy = P.pos.y;
    { const s = Math.sin(w.yaw), c = Math.cos(w.yaw); w.x += (s * v + c * AXLE * w.yr) * dt; w.y += (-c * v + s * AXLE * w.yr) * dt; w.yaw += w.yr * dt; if (w.slide) { w.x += w.slide[0] * dt; w.y += w.slide[1] * dt; w.slide = null; } }
    // whatever is in the way pushes back, at the place where it is touched: that turns it, too
    let hit = 0; if (so && !w.ghost) for (let n = 0; n < 3; n++) for (const [f, l, r] of PARTS) { const [x, y] = at(f, l); let d = so.at(so.D, x, y, o) - .025, nx = o.x, ny = o.y; const e = so.at(so.E, x, y); if (d < .03 && e > .05) { so.at(so.E, x, y, o); d = -e; nx = -o.x; ny = -o.y; } for (let i = 0; i < L.length; i += 5) { const g = so.far(L, i, x, y, o) - L[i + 4]; if (g < d) { d = g; nx = o.x; ny = o.y; } } const g = d - r; if (g >= 0) continue; const s = Math.sin(w.yaw), c = Math.cos(w.yaw), jac = nx * (f * c - l * s) + ny * (f * s + l * c), lam = -g / (1 + jac * jac / .30); w.x += nx * lam; w.y += ny * lam; w.yaw += jac * lam / .30; hit = Math.max(hit, -(nx * s - ny * c)); }
    { const s = Math.sin(w.yaw), c = Math.cos(w.yaw), real = ((w.x - fx0) * s - (w.y - fy0) * c) / Math.max(dt, 1e-4); if (hit > .35 && v > .5) w.knock?.(v); if (Math.sign(v) * (v - real) > .02) { w.v = Math.sign(v) * Math.max(0, Math.min(Math.abs(v), Math.max(0, real * Math.sign(v)) + .03)); if (hit > .35) w.va = 0; }
      // she keeps pushing and something keeps standing there: round it, on the side with room
      w.stuck = hit > .35 && want > .2 && real < .12 ? (w.stuck || 0) + dt : Math.max(0, (w.stuck || 0) - 2 * dt); if (w.stuck > .30 && !w.to) { w.stuck = 0; const r = l => { const [x, y] = at(1.0, l); return so ? so.room(x, y, o) : 1; }; w.round = Math.min(r(-.5), r(-1.0)) >= Math.min(r(.9), r(1.4)) - .05 ? -1.0 : 1.0; w.rt = .9; }
      w.roll += real / .335 * dt; if (real < 0) w.crank -= real / .335 * .42 * dt;
      if (real > .05) { w.tk += real * dt; if (w.tk > .27) { w.tk = 0; S.tick1(.35 + 1.1 * Math.min(1, real / 1.7)); w.heard?.(real); } } S.wheel = Math.abs(real) * 1.6; }
    // she beside it
    let yr = wrap(w.yaw - yaw0) / Math.max(dt, 1e-4); w.steer = damp(w.steer, cl(Math.atan2(yr * 1.02, Math.max(Math.abs(w.v), .45)) * (w.v < -.02 ? -1 : 1) * 1.15, -.58, .46), 7, dt); w.lean = damp(w.lean, -.045 - cl(yr * w.v * .05, -.06, .06) + .012 * Math.sin(w.roll * .7) + (w.tip || 0), 6, dt);
    // the bar swings away from her or towards her, and she keeps up with it on her feet
    near_('b', (w.ahead ?? BACK) + .15 * ss(0, .58, -w.steer) - .13 * ss(0, .46, w.steer), BACK, dt); near_('l', (w.side ?? SIDE) - .03 * ss(0, .58, -w.steer) + .04 * ss(0, .46, w.steer), SIDE, dt); const [x, y] = at(w.b, w.l); P.pos.x = x; P.pos.y = y; const tw = w.tw || 0; w.tw = damp(tw, w.twist || 0, 3.4, dt); P.yaw = w.yaw + w.tw; yr += (w.tw - tw) / Math.max(dt, 1e-4); P.yr = yr; const s = Math.sin(P.yaw), c = Math.cos(P.yaw), sp = ((x - jx) * s - (y - jy) * c) / Math.max(dt, 1e-4), pv = P.v; P.v = damp(P.v, Math.max(0, sp), 20, dt); if (P.v < .03 && !want) P.v = 0;
    { const k = 5.5; if (!want) left = Math.max(0, 2 * w.v / k + w.va / k / k); P.st.rem = left ?? 0; }        // how far she still goes: that is where her last step lands
     { const g = climbing(x, -y, s, c, P.v, P.st.rem), d = P.y - g, j = (P.vy || 0) + 13 * d, e = Math.exp(-13 * dt); P.y = g + (d + j * dt) * e; P.vy = ((P.vy || 0) - 13 * j * dt) * e; } Object.assign(P.st, { speed: P.v, to: want > 0 && left == null ? Math.max(want - (w.yr > 0 ? w.yr * SIDE : 0), .1) : 0, yawRate: yr, accel: cl((P.v - pv) / Math.max(dt, .001), -6, 6) });
    if (P.v > .15) { const a = Math.floor(J.prev * 2 + .02), b = Math.floor(J.phase * 2 + .02); if (a !== b) { P.steps++; P.onstep?.(P.v, level().hard(x, y)); } } P.st.swingV = 0; pose(dt); hands(); P.body(dt);
  }
  // ---- it leans there, and she takes it. or: it stands there and she has it already
  w.start = (x, y, yaw, lean = -.04) => { Object.assign(w, { on: true, x, y, yaw, lean, v: 0, va: 0, yr: 0, steer: w.steer || 0, back: false, to: null, tip: 0, b: BACK, bv: 0, l: SIDE, lv: 0, ahead: BACK, twist: 0, tw: 0, side: null }); B().held = true; P.auto = P.want = null; P.st.busy = true; G.sim = go; };
  w.take = async () => { const r = B().root, yaw = r.rotation.y, l = r.rotation.z, hx = r.position.x, hy = -r.position.z, s = Math.sin(yaw), c = Math.cos(yaw), X = hx + s * BACK + c * SIDE, Y = hy - c * BACK + s * SIDE; await new Promise(ok => { P.auto = { x: X + c * .10, y: Y + s * .10, t: 5, done: ok }; }); P.want = yaw; await G.over(.42); for (let i = 0; i < 40 && (P.want != null || P.v > .05); i++) await G.over(.03); w.steer = .28; w.roll = .4; w.crank = -.6; w.h = r.position.y - .015; w.fh = null; const x0 = P.pos.x, y0 = P.pos.y;
    // one hand, then the other, and then it comes up
    w.start(hx, hy, yaw, l); G.sim = null; const hold = dt => { P.pos.x = damp(P.pos.x, X, 3, dt); P.pos.y = damp(P.pos.y, Y, 3, dt); pose(dt, true); hands(); }; w.hands = { L: 1 }; G.tasks.add(hold); await G.over(.34); w.hands = { L: 1, R: 1 }; await G.over(.40); S.stand(); S.hitN(2600, 5, .07, .05, 'bandpass', .08); await G.over(.62, u => { w.lean = mix(l, -.045, ss(0, 1, u)); w.steer = mix(.28, .04, ss(.1, 1, u)); }); G.tasks.delete(hold); P.v = 0; G.sim = go; };
  w.drop = () => { w.on = false; w.hands = null; P.st.hands = null; P.st.busy = false; B().held = false; S.wheel = 0; if (G.sim === go) G.sim = null; };
  // somebody talks to her from over there: she turns to them as far as she can and keeps one hand on the bar. null: and on
  const near = () => mine('R', V(.20, .99, .15), J.palm('R', [-1, -.35, .2], [-.3, -1, 0]), [-.6, -.5, -.6], 1.6, 2.4);
  w.aside = p => { const a = p ? wrap(Math.atan2(p[0] - w.x, w.y - p[1]) - w.yaw) : 0; w.twist = a > 0 ? cl(a - .75, 0, 1.15) : cl(a + .75, -.35, 0); if (w.twist > .4) { w.side = .58; w.ahead = -.03; w.hands = { R: near }; } else { w.side = null; w.ahead = BACK; w.hands = { L: 1, R: 1 }; } };
  w.goTo = (x, y, yaw, v = .8, t = 6) => new Promise(ok => { w.to = { x, y, yaw, v, t, done: ok }; }); w.pose = pose; w.reach = mine; w.bar = barL; w.seat = seat; w.go = go; return w;
}
